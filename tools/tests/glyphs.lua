-- Record the first use of each font and bitmap index in this replay.
return function(hook, out, frame)
  local file = assert(io.open(out .. "glyphs.tsv", "w"))
  local seen = {glyph={}, command={}, symbol={}}
  local function record(kind, index)
    if seen[kind][index] then return end
    seen[kind][index] = true
    file:write(frame(), "\t", kind, "\t", index, "\n")
    file:flush()
  end
  -- A holds the decoded index just before the offset-table lookup.
  hook(0xC4B882, function() record("glyph", emu.getState()["cpu.a"] & 0xffff) end)
  -- Both bitmap readers take an 8-bit index in direct page $00.
  hook(0xC4A6E9, function() record("command", emu.read(0, emu.memType.snesWorkRam)) end)
  hook(0xC4A768, function() record("symbol", emu.read(0, emu.memType.snesWorkRam)) end)
end
