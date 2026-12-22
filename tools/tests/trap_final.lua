-- Final eight trap types on the private 1F journal. Use Trap > Step.
return function(phase, press, shot, hook, ram, log, fail, now)
  local coins=tonumber(phase:match("^g(%d+)$"))
  local kind=coins and 30 or assert(({bomb=21,nopick=24,vanish=25,roadvanish=25,
                                      monster=26,rage=27,hextrap=28,blind=29})[phase])
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function balance() return ram(0x893F)+256*ram(0x8940)+65536*ram(0x8941) end
  local start=20+64*17
  local tile=0x9EDF+start
  local function actors()
    local n=0
    for i=0,18 do
      local x,y=ram(0x85B5+i),ram(0x85C9+i)
      if x<64 and y<42 and ram(0x945F+x+64*y)==i then n=n+1 end
    end
    log("actors",n)
  end
  local function snapshot()
    if kind==21 then
      record("fuse",ram(0xD3B0),ram(0x899C),ram(0x899D),ram(0x899E),ram(0x8604),ram(0x8B8C+119))
    elseif kind==24 then
      record("floor",ram(0x89B6),ram(0x85C8),ram(0x85DC),ram(0x894F),ram(tile+1),ram(0x8B8C+119))
    elseif kind==25 or kind==29 then
      record("status",ram(0xD3B0),ram(0xD3CF),ram(0x86B8),ram(0x862C),ram(0x8604),ram(0x8618))
    elseif kind==26 then
      actors()
      -- Two existing items in this room plus the rice ball placed to the east.
      for _,d in ipairs({1,-64,1-128}) do
        local item,actor=ram(tile+d),ram(0x945F+start+d)
        record("square",item,item<128 and ram(0x8B8C+item) or 255,
               actor,actor<19 and ram(0x85A1+actor) or 255)
      end
    elseif kind==27 then
      for _,i in ipairs({10,11,13}) do
        record("aura",i,ram(0xD420+i),ram(0x8731+i))
      end
    elseif kind==28 then
      record("rice",ram(0x894F),ram(0x8B8C+119),ram(0x8C0C+119))
    else
      log("gitan",balance())
    end
  end
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  at(2070,function()
    if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0xD5F2)~=1 or ram(tile)~=128 then
      return fail("unexpected starting square")
    end
    set(tile,0xE0+kind)
    if coins then
      for i=0,2 do set(0x893F+i,(coins>>(8*i))&255) end
    elseif kind==24 or kind==26 then
      if ram(0x894F)~=119 or ram(tile+1)~=128 then return fail("cannot place food") end
      set(0x894F,255) set(tile+1,119)
    elseif kind==25 or kind==29 then
      for i=0,18 do set(0x86E1+i,160) end -- keep enemies asleep during recovery
    elseif kind==27 then
      -- Move two sleepers into Shiren's room. Leave a third in another room.
      for i=10,11 do
        local old=0x945F+ram(0x85B5+i)+64*ram(0x85C9+i)
        local y=i==10 and 17 or 15
        local dest=0x945F+21+64*y
        if ram(old)~=i or ram(dest)~=128 then return fail("occupied rage fixture") end
        set(old,128) set(dest,i)
        set(0x85B5+i,21) set(0x85C9+i,y) set(0x87BD+i,ram(0x87BD+19))
      end
    end
  end)
  press(2120,"x") press(2210,"down") press(2300,"a") press(2480,"a")
  at(2400,function() log("trap",ram(tile)) snapshot() end)
  at(2492,snapshot)
  message((kind==26 or kind==27) and 2650 or 2540,"trigger")
  if kind==21 then
    press(2780,"a") press(2940,"a") press(3090,"a")
    for _,t in ipairs({2650,2840,3100,3250}) do at(t,snapshot) end
    message(3250,"blast")
  elseif kind==24 then
    press(3030,"right") message(3170,"blocked") at(3190,snapshot)
  elseif kind==25 or kind==29 then
    at(2750,snapshot)
    if phase=="roadvanish" then
      -- As in the journal test, select the two alternate stat branches.
      hook(0x49E0A0,function() if now()>2700 then set(0x87BC,1) end end)
      hook(0x4A5480,function() if now()>2700 then set(0xD5EE,7) end end)
    end
    press(2780,"x") shot(2840,"stats",23,141,210,50)
    if phase=="roadvanish" then return 2900 end
    press(3000,"b")
    -- Stop holding A+B on the recovery turn.
    press(3150,"wait",kind==25 and 213 or 57)
    at(kind==25 and 3350 or 3200,snapshot)
    at(kind==25 and 3370 or 3210,snapshot)
    message(kind==25 and 3390 or 3250,"recovered")
    if kind==25 then
      press(3590,"x") shot(3650,"restored",23,141,210,50)
      return 3700
    end
    return 3450
  elseif kind==26 or kind==27 then
    press(2780,"a") message(2840,"effect") message(2960,"attack")
    at(3050,function() log("hp",ram(0x8604)) end)
  elseif kind==28 then
    press(2780,"x") press(2930,"a") shot(3010,"food",25,46,152,16)
    press(3050,"a") press(3200,"a") message(3250,"blocked") at(3350,snapshot)
  else
    -- Read the actual comparison operand after the game subtracts Gitan.
    hook(0x477970,function() log("check",ram(0x893F)+256*ram(0x8940)) end)
    at(2700,function()
      for p=0,64*42-1 do
        local slot=ram(0x9EDF+p)
        if slot<128 and ram(0x8B8C+slot)==121 then record("letter",slot,p%64,p//64) end
      end
    end)
    if coins==196853 or coins==200704 then
      press(2780,"a") message(2840,"drop")
      press(3090,"left") press(3270,"up") message(3340,"pickup")
      at(3450,function() record("bag",ram(0x8950),ram(0x8B8C+118),ram(tile-65)) end)
      return 3500
    end
    return 2850
  end
  return 3400
end
