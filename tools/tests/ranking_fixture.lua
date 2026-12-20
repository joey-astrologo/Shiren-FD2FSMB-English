local frames = 0
emu.addMemoryCallback(function()
  emu.stop(0)
end, emu.callbackType.exec, 0x5797F0, 0x5797F0, emu.cpuType.snes, emu.memType.snesMemory)
emu.addEventCallback(function()
  frames = frames + 1
  if frames == 300 then emu.stop(1) end
end, emu.eventType.endFrame)
