-- Boot a ROM headlessly in Mesen, log CPU state and save a screenshot every
-- 200 frames, then stop.
--
--   FD2_OUT=/some/dir FD2_FRAMES=3000 \
--     /Applications/Mesen.app/Contents/MacOS/Mesen --testrunner --timeout=120 <rom> boot_test.lua
--
-- Writes boot_log.txt and boot_NNNN.png into FD2_OUT (which must exist).
-- A program counter stuck in bank 00 below $2000 means the game has crashed.
-- Leave the controller idle for the same opening sequence as core_matrix.py.

local out = (os.getenv("FD2_OUT") or ".") .. "/"
local last = tonumber(os.getenv("FD2_FRAMES") or "3000")
local frame = 0
local log = io.open(out .. "boot_log.txt", "w")
local sample = os.getenv("FD2_SAMPLE")
local seedReturn = false
if os.getenv("FD2_VERIFY_RETURN") == "1" then
  emu.addMemoryCallback(function()
    if not seedReturn then
      log:write("seed returned to C6:0086 at frame " .. frame .. "\n")
      seedReturn = true
    end
  end, emu.callbackType.exec, 0xC60086, 0xC60086, emu.cpuType.snes, emu.memType.snesMemory)
end

emu.addEventCallback(function()
  frame = frame + 1
  if frame == 1 and sample then
    local actual = ""
    for addr = 0xB36000, 0xB36005 do
      actual = actual .. string.format("%02x", emu.read(addr, emu.memType.snesMemory, false))
    end
    if actual ~= sample then
      log:write("ERROR SRAM expected " .. sample .. " got " .. actual .. "\n")
      log:close()
      emu.stop(1)
      return
    end
  end
  if frame % 200 == 0 or frame == last then
    local st = emu.getState()
    local png = emu.takeScreenshot()
    local f = io.open(out .. string.format("boot_%04d.png", frame), "wb")
    if f then f:write(png); f:close() end
    log:write(string.format("frame %d pc %02X:%04X png %d\n", frame, st["cpu.k"] or -1, st["cpu.pc"] or -1, #png))
    log:flush()
  end
  if frame >= last then
    if os.getenv("FD2_VERIFY_RETURN") == "1" and not seedReturn then
      log:write("ERROR missing seed return to C6:0086\n")
    end
    log:close()
    emu.stop(0)
  end
end, emu.eventType.endFrame)
