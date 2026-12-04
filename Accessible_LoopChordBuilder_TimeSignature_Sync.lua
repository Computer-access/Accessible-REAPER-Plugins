-- REAPER Lua Script: Accessible Loop and Chord Builder - Time Signature Sync
--
-- What it does:
--   A JSFX plugin cannot change REAPER's time signature. This small script does it for the plugin.
--   While it runs, it watches every "Accessible Loop and Chord Builder" plugin (normal FX chain and Input FX chain).
--   Every pattern name starts with its time signature (for example "7/8 3+2+2 - Rock" or "16/4 Teentaal - Theka").
--   The script sets that time signature at the start of the project (time 0).
--   The Drums pattern decides; with Drums Off, the Chords pattern decides.
--   The tempo (BPM) is not changed.
--
-- How to use:
--   1. Actions > Show action list > New action > Load ReaScript, and choose this file. (Do this once.)
--   2. Run the action once to start it. Run it again to stop it. It also stops when REAPER closes.
--      Tip: with the SWS extension you can add it to REAPER's startup actions.
--   3. If you have OSARA installed, you hear a short message every time the time signature changes.
--
-- Notes:
--   - Only the first time signature marker (at project start) is changed. Later markers are left alone.
--   - If several plugins are found, the one on the selected track is used first.

local PLUGIN_NAME = "Loop and Chord Builder"
local EXT = "AccessibleLoopChordBuilderTSSync"
local CHECK_EVERY = 0.25   -- seconds between checks (keeps REAPER light)

-- Running the action again stops this instance (no "script is already running" question).
if reaper.set_action_options then reaper.set_action_options(1) end

local last_num, last_den = nil, nil
local last_check = 0

local function say(msg)
  if reaper.osara_outputMessage then reaper.osara_outputMessage(msg) end
end

local function find_param(track, fx, want)
  local n = reaper.TrackFX_GetNumParams(track, fx)
  for p = 0, n - 1 do
    local _, pname = reaper.TrackFX_GetParamName(track, fx, p, "")
    if (pname or ""):lower() == want then return p end
  end
  return nil
end

-- the time signature at the start of a pattern name, for example "7/8 3+2+2 - Rock"
local function ts_of(track, fx, p)
  if not p then return nil end
  local _, text = reaper.TrackFX_GetFormattedParamValue(track, fx, p, "")
  local num, den = (text or ""):match("^%s*(%d+)/(%d+)")
  if num then return tonumber(num), tonumber(den) end
  return nil
end

-- returns num, den, on ("on" is false when both lists are Off)
local function read_from_track(track)
  -- normal FX chain, then Input FX chain (index offset 0x1000000)
  local chains = { { reaper.TrackFX_GetCount(track), 0 }, { reaper.TrackFX_GetRecCount(track), 0x1000000 } }
  for _, ch in ipairs(chains) do
    for i = 0, ch[1] - 1 do
      local fx = i + ch[2]
      local _, fxname = reaper.TrackFX_GetFXName(track, fx, "")
      if (fxname or ""):find(PLUGIN_NAME, 1, true) then
        local num, den = ts_of(track, fx, find_param(track, fx, "drums"))   -- the drums decide
        if not num then num, den = ts_of(track, fx, find_param(track, fx, "chords")) end
        if num then return num, den, true end
        return 0, 0, false
      end
    end
  end
  return nil
end

local function find_plugin_values()
  local sel = reaper.GetSelectedTrack(0, 0)
  if sel then
    local n, d, on = read_from_track(sel)
    if n then return n, d, on end
  end
  for t = 0, reaper.CountTracks(0) - 1 do
    local n, d, on = read_from_track(reaper.GetTrack(0, t))
    if n then return n, d, on end
  end
  return nil
end

local function apply_time_signature(num, den)
  if num < 1 or den < 1 then return false end
  local cur_num, cur_den, bpm = reaper.TimeMap_GetTimeSigAtTime(0, 0)
  if cur_num == num and cur_den == den then return false end
  reaper.Undo_BeginBlock()
  local idx = -1
  for i = 0, reaper.CountTempoTimeSigMarkers(0) - 1 do
    local ok, timepos = reaper.GetTempoTimeSigMarker(0, i)
    if ok and timepos < 0.0001 then idx = i break end
  end
  if idx >= 0 then
    local _, timepos, measurepos, beatpos, mbpm, _, _, lin = reaper.GetTempoTimeSigMarker(0, idx)
    reaper.SetTempoTimeSigMarker(0, idx, timepos, measurepos, beatpos, mbpm, num, den, lin)
  else
    reaper.SetTempoTimeSigMarker(0, -1, 0, -1, -1, bpm, num, den, false)
  end
  reaper.UpdateTimeline()
  reaper.Undo_EndBlock("Loop and Chord Builder: set time signature " .. num .. "/" .. den, -1)
  return true
end

local _, _, sec, cmd = reaper.get_action_context()

local function set_toggle(state)
  if cmd and cmd ~= 0 then
    reaper.SetToggleCommandState(sec, cmd, state)
    reaper.RefreshToolbar2(sec, cmd)
  end
end

local function loop()
  if reaper.GetExtState(EXT, "active") ~= "1" then
    set_toggle(0)
    return
  end
  local now = reaper.time_precise()
  if now - last_check >= CHECK_EVERY then
    last_check = now
    local num, den, on = find_plugin_values()
    if num and on and (num ~= last_num or den ~= last_den) then
      last_num, last_den = num, den
      if apply_time_signature(num, den) then
        say("Time signature " .. num .. " " .. den)
      end
    elseif num and not on then
      last_num, last_den = nil, nil
    end
  end
  reaper.defer(loop)
end

local function stop()
  reaper.SetExtState(EXT, "active", "0", false)
  set_toggle(0)
end

if reaper.GetExtState(EXT, "active") == "1" and not reaper.set_action_options then
  -- older REAPER: a second run stops the first one
  reaper.SetExtState(EXT, "active", "0", false)
  say("Time signature sync stopped")
else
  reaper.SetExtState(EXT, "active", "1", false)
  set_toggle(1)
  say("Time signature sync started")
  reaper.atexit(function() stop(); say("Time signature sync stopped") end)
  loop()
end
