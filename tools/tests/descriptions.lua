-- Synthetic coverage of plain item names and descriptions. Resume a private
-- save, open Info on the rice ball, and substitute the two nested text IDs.
-- No item data is changed. Real item selection is checked in gameplay.lua.
local out = assert(os.getenv("FD2_OUT")) .. "/"
local log = assert(io.open(out .. "descriptions.tsv", "w"))
local names = {}
for id in assert(os.getenv("FD2_ITEMS")):gmatch("%d+") do
  table.insert(names, tonumber(id))
end
local frame, target, stage, stopped = 0, nil, 0, false
local function fail(reason)
  if stopped then return end
  stopped = true
  log:write(frame, "\t", tostring(target), "\t", reason, "\n")
  log:close()
  local png = assert(io.open(out .. "failure.png", "wb"))
  png:write(emu.takeScreenshot())
  png:close()
  emu.stop(1)
end
local function hook(pc, cb)
  emu.addMemoryCallback(cb, emu.callbackType.exec, pc, pc,
                        emu.cpuType.snes, emu.memType.snesMemory)
end
dofile(os.getenv("FD2_GLYPHS"))(hook, out, function() return frame end)
hook(0xC5E928, function() fail("line overflow") end)
hook(0xC5E95B, function() fail("page overflow") end)
hook(0xC4B999, function()
  if not target then return end
  local mem = emu.memType.snesWorkRam
  local id = emu.read(0, mem) + 256 * emu.read(1, mem)
  if stage == 0 and id == 404 then
    stage = 1
  elseif (stage == 1 and id == 939) or (stage == 2 and id == 1534) then
    local replacement = target + (stage == 1 and 0 or 595)
    emu.write(0, replacement % 256, mem)
    emu.write(1, replacement // 256, mem)
    stage = stage + 1
  end
end)
local inputs = {}
local function press(t, key)
  for i = t, t+2 do inputs[i] = key end
end
press(410, "start")
for _, t in ipairs({510,730,850,1000,1170,1340,1770}) do press(t, "a") end
press(1640, "x")
local start, stride = 1860, 60
for i = 1, #names do
  local at = start + (i-1)*stride
  press(at, "a")
  press(at+12, "up")
  press(at+24, "a")
  press(at+48, "b")
end
emu.addEventCallback(function()
  if inputs[frame] then emu.setInput({[inputs[frame]]=true}, 0) end
end, emu.eventType.inputPolled)
emu.addEventCallback(function()
  if stopped then return end
  frame = frame + 1
  if frame < start then return end
  local t = (frame-start) % stride
  local i = 1 + (frame-start) // stride
  if t == 0 then
    target, stage = names[i], 0
  elseif t == 46 then
    if stage ~= 3 then return fail("Info lookup sequence stopped at "..stage) end
    local buffer = emu.getScreenBuffer()
    if #buffer ~= 256*239 then return fail("unexpected screen dimensions") end
    local lines = 0
    for y = 88, 136, 16 do
      local count = 0
      for j = y, y+13 do
        for x = 15, 239 do
          local c = buffer[1+j*256+x]
          if math.min((c>>16)&255,(c>>8)&255,c&255) >= 175 then count=count+1 end
        end
      end
      if count > 0 then lines = lines + 1 end
    end
    local png = assert(io.open(out .. target .. ".png", "wb"))
    png:write(emu.takeScreenshot())
    png:close()
    log:write(frame, "\t", target, "\t", lines, "\n")
    log:flush()
    target = nil
    if i == #names then
      stopped = true
      log:close()
      emu.stop(0)
    end
  end
end, emu.eventType.endFrame)
