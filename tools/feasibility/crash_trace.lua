-- Stop the moment execution leaves ROM, and write the last 400 executed
-- addresses plus the CPU registers and the top of the stack.
--
--   FD2_OUT=/some/dir \
--     /Applications/Mesen.app/Contents/MacOS/Mesen --testrunner --timeout=120 <rom> crash_trace.lua
--
-- Writes crash_log.txt into FD2_OUT (which must exist). "Leaving ROM" means
-- executing below $2000 in banks 00-3F or 80-BF, or anywhere in 7E/7F.
-- Gives up cleanly after FD2_FRAMES frames (default 700) if nothing goes wrong.

local out = (os.getenv("FD2_OUT") or ".") .. "/"
local limit = tonumber(os.getenv("FD2_FRAMES") or "700")
local log = io.open(out .. "crash_log.txt", "w")
local frame, done = 0, false
local ring, rp, RN = {}, 0, 400

local function onExec(addr)
  if done then return end
  rp = rp % RN + 1
  ring[rp] = addr
  local bank, lo = addr >> 16, addr & 0xFFFF
  local low = lo < 0x2000 and (bank < 0x40 or (bank >= 0x80 and bank < 0xC0))
  if not (low or bank == 0x7E or bank == 0x7F) then return end
  done = true
  local st = emu.getState()
  log:write(string.format("BAD EXEC at %06X, frame %d\n", addr, frame))
  log:write(string.format("A=%04X X=%04X Y=%04X SP=%04X D=%04X DBR=%02X P=%02X\n",
    st["cpu.a"] or 0, st["cpu.x"] or 0, st["cpu.y"] or 0, st["cpu.sp"] or 0,
    st["cpu.d"] or 0, st["cpu.dbr"] or 0, st["cpu.ps"] or 0))
  local sp = st["cpu.sp"] or 0x1FF
  local s = "stack:"
  for i = 1, 24 do
    s = s .. string.format(" %02X", emu.read((sp + i) & 0xFFFF, emu.memType.snesMemory))
  end
  log:write(s .. "\nlast " .. RN .. " executed addresses, oldest first:\n")
  local line = ""
  for i = 1, RN do
    local e = ring[(rp + i - 1) % RN + 1]
    if e then line = line .. string.format("%06X ", e) end
    if i % 12 == 0 then log:write(line .. "\n"); line = "" end
  end
  log:write(line .. "\n")
  log:close()
  emu.stop(0)
end

emu.addMemoryCallback(onExec, emu.callbackType.exec, 0x000000, 0xFFFFFF, emu.cpuType.snes, emu.memType.snesMemory)
emu.addEventCallback(function()
  frame = frame + 1
  if frame > limit and not done then
    done = true
    log:write("no bad exec by frame " .. limit .. "\n")
    log:close()
    emu.stop(0)
  end
end, emu.eventType.endFrame)
