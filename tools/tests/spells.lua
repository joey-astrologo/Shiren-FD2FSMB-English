local folder = assert(os.getenv("FD2_OUT")) .. "/"
local log = assert(io.open(folder .. "results.tsv","w"))
local cases = assert(io.open(os.getenv("FD2_CASES"),"rb"))
local mem = emu.memType.snesWorkRam
local function hook(pc, callback)
  emu.addMemoryCallback(callback, emu.callbackType.exec, pc, pc,
                        emu.cpuType.snes, emu.memType.snesMemory)
end
hook(0x579040, function()
  local input = cases:read(6)
  if not input then
    cases:close()
    log:close()
    emu.stop(0)
    return
  end
  for i, addr in ipairs({0x8c8c,0x8d0c,0x8f0c,0x8f8c,0x8c0c,0x8d8c}) do
    emu.write(addr,string.byte(input,i),mem)
  end
end)
hook(0x579090, function()
  local values = {}
  for i=0x10,0x14 do values[#values+1] = emu.read(i,mem) end
  log:write(table.concat(values,"\t"),"\n")
  log:flush()
end)
local frame = 0
emu.addEventCallback(function()
  frame = frame + 1
  if frame == 1200 then emu.stop(1) end
end, emu.eventType.endFrame)
