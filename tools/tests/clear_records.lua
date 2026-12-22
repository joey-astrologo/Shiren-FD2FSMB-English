-- Walk to the Valley Inn sign. All selections use controller input.
return function(phase, press, shot, hook, ram, log, fail, now)
  local first, last = phase:match("^boards_(%d)_(%d)$")
  local empty = phase == "empty"
  if empty then first, last = 0, 0 end
  assert(first and last)
  press(940,"left")
  for _, t in ipairs({1100,1200,1300}) do press(t,"a") end
  press(1700,"road",385)
  press(2170,"up")
  hook(0x462100,function()
    if ram(0x85C8) ~= 30 or ram(0x85DC) ~= 18 or ram(0xD5F9) ~= 8 then
      fail("unexpected position at Valley Inn")
    end
  end)
  hook(0x462123,function() log("board",ram(0)) end)
  hook(0xC62525,function()
    local id = ram(0)+256*ram(1)
    if id == 3172 or id == 3174 then
      log("number",ram(2)+256*ram(3)+65536*ram(4)+16777216*ram(5))
    elseif id == 3173 then
      log("time",table.concat({ram(2),ram(3),ram(4)}," "))
    end
  end)
  local t = 2240
  for i = tonumber(first),tonumber(last) do
    press(t,"a")
    if empty then shot(t+100,"heading",16,177,224,33) end
    press(t+140,"a")
    for j = 1,i do press(t+280+j*25,"down") end
    t = t+360+i*25
    shot(t-15,"choice"..i,60,41,136,160)
    press(t,"a")
    shot(t+140,"record"..i,16,177,224,33)
    press(t+180,"a")
    t = t+320
  end
  return t
end
