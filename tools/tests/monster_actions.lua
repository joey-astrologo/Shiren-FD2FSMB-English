-- Ghost Musha through Impasse Dragon on a private Impasse Valley 1F journal.
return function(phase,press,shot,hook,ram,log,fail,now)
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function square(x,y) return 0x945F+x+64*y end
  local function turn() return ram(0xD3B0) end
  local test,n=phase:match("^([a-z]+)(%d*)$")
  local rank=tonumber(n) or 1
  local family=assert(({ghost=24,threshold=25,above=25,chicken=26,owl=27,spare=27,
                        gator=28,peetan=29,drop=29,front=30,rear=30,
                        bell=31,chorus=31,leap=32,solo=32})[test])
  local x=family==24 and 18 or (family==28 or family>=31) and 19 or 21
  local actor,other=16,17
  local spawned=false
  hook(0xC200E1,function()
    if now()>=1602 then
      record("create",ram(0),ram(1),ram(3),ram(4))
      return
    end
    if now()>=1500 or ram(0)~=34 or ram(1)~=14 or ram(3)~=57 then return end
    if spawned or ram(4)~=1 then return fail("unexpected Kid Tengu spawn") end
    spawned=true
    set(0,x) set(1,17) set(3,family) set(4,rank)
  end)
  hook(0x4A4680,function() record("damage",ram(0),ram(2)) end)
  at(1602,function()
    local src,dst=square(34,14),square(x,17)
    if not spawned or ram(src)~=actor or ram(dst)~=128 or ram(0x85B5+actor)~=x
       or ram(0x85C9+actor)~=17 or ram(0x85C8)~=20 or ram(0x85DC)~=17
       or ram(0x85A1+actor)~=family or ram(0x8619+actor)~=rank then
      return fail("unexpected encounter")
    end
    set(src,128) set(dst,actor)
    for i=0,18 do if i~=actor then set(0x86E1+i,140) end end
    if test~="peetan" then set(0x8731+actor,0) end
    set(0x8604,160) set(0x8618,160)
    if test=="ghost" or test=="leap" then
      -- Give the ghost a host or the dragon a monster directly behind it.
      local old=square(ram(0x85B5+other),ram(0x85C9+other))
      if ram(old)~=other or ram(dst-1)~=128 or ram(0x85A1+other)~=56 then
        return fail("unexpected Bandit position")
      end
      set(old,128) set(dst-1,other)
      set(0x85B5+other,x-1) set(0x85C9+other,17) set(0x87BD+other,ram(0x87BD+actor))
    elseif family==25 then
      set(0x85F1+actor,ram(0x8605+actor)//3+(test=="threshold" and 1 or 2))
    elseif test=="owl" or test=="drop" then
      set(0x85F1+actor,1)
    elseif family==30 then
      set(0x85DD+actor,test=="front" and 4 or 0)
    end
    record("spawn",family,rank,ram(0x85F1+actor),ram(0x8605+actor),ram(0x876D+actor))
  end)
  for _,t in ipairs({1000,1170,1340,1750}) do press(t,"a") end
  local function defeat()
    message(1910,"hit") press(2150,"a") message(2260,"defeat")
    if phase~="drop1" then press(2340,"a") message(2440,"level") end
  end
  if test=="ghost" then
    local function host()
      record("host",ram(0x85F1+actor),ram(square(18,17)),ram(square(17,17)),
             ram(0x85A1+other),ram(0x8619+other),ram(0x85F1+other))
    end
    at(1650,host) at(1900,host)
    message(1910,"possession") press(2150,"a") message(2260,"promotion")
    return 2300
  elseif family==25 then
    local function form()
      record("form",turn(),ram(0x85A1+actor),ram(0x8619+actor),ram(0x85F1+actor),
             ram(0x85B5+actor),ram(0x85C9+actor),ram(0x876D+actor))
    end
    at(1760,form)
    if test=="threshold" then
      message(1910,"hit") press(2150,"a") message(2260,"change") at(2290,form)
      return 2310
    end
    message(1790,"hit") message(1850,"first") message(1960,"second") at(2010,form)
    return 2060
  elseif test=="chicken" then
    defeat()
    at(2500,function() record("reward",ram(0x85F1+actor),ram(square(21,17)),ram(0x8640)) end)
    return 2520
  elseif family==27 then
    local function room()
      local roomId=ram(0x87D0)
      record("room",roomId,ram(0xC166+roomId)&1,ram(0x85F1+actor))
    end
    at(1650,room)
    if test=="owl" then
      defeat() at(2500,room)
      return 2520
    end
    message(1790,"hit") message(1910,"attack") at(1970,room)
    return 2020
  elseif family==28 then
    for i,t in ipairs({1820,1870,1910,1960}) do
      if i<=rank then message(t,"attack"..i) end
    end
    at(2030,function() record("round",turn(),ram(0x8604)) end)
    return 2080
  elseif test=="peetan" then
    local function escape()
      local px,py=ram(0x85B5+actor),ram(0x85C9+actor)
      record("location",turn(),px,py,ram(square(px,py)),ram(0x85F1+actor))
    end
    message(1800,"hit") message(1910,"warp") at(2000,escape)
    press(2150,"a") at(2300,escape)
    return 2330
  elseif test=="drop" then
    local tile=0x9EDF+21+64*17
    defeat()
    at(2490,function()
      local slot=ram(tile)
      if slot>=128 then return fail("missing drop") end
      record("drop",slot,ram(0x8B8C+slot),ram(0x8950))
    end)
    press(2530,"right") message(2630,"pickup")
    at(2700,function()
      local slot=ram(0x8950)
      if slot>=128 then return fail("pickup failed") end
      record("bag",slot,ram(0x8B8C+slot),ram(tile))
    end)
    return 2730
  elseif family==30 then
    at(1650,function() log("facing",ram(0x85DD+actor)) end)
    at(1760,function() log("hp",ram(0x85F1+actor)) end)
    if test=="front" then
      message(1787,"hit") message(1910,"reply")
      return 2060
    end
    defeat()
    return 2520
  elseif family==31 then
    -- Supply the decision to call for help in two cases. The game chooses
    -- the count, families and positions. The longer Chopin fight uses all rolls.
    if test=="bell" then
      hook(0xC21A8D,function() set(0,0) log("call",ram(0)) end)
    end
    hook(0xC21AB8,function() log("count",ram(0)) end)
    local function helpers()
      for i=0,9 do
        if ram(0x85F1+i)>0 then
          local sx,sy=ram(0x85B5+i),ram(0x85C9+i)
          if ram(square(sx,sy))~=i then return fail("missing summoned actor") end
          record("helper",sx,sy,ram(0x85A1+i),ram(0x8619+i))
        end
      end
    end
    if test=="chorus" then
      for t=2150,2910,190 do press(t,"a") end
      at(2950,helpers) message(3010,"summon")
      return 3020
    end
    at(1815,helpers) message(1910,"summon")
    return 2030
  else
    local function line()
      record("line",ram(square(18,17)),ram(square(19,17)),ram(square(20,17)),
             ram(square(21,17)),ram(0x85B5+actor),ram(0x8604))
    end
    at(1650,line) at(1910,line)
    if test=="leap" then
      press(2150,"a") message(2190,"hit") message(2260,"reply")
      return 2320
    end
    message(1910,"attack")
    return 2040
  end
end
