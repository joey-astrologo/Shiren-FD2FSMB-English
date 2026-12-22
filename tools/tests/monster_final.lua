-- Staring Snake through Keyaki on a private Impasse Valley 1F journal.
return function(phase,press,shot,hook,ram,log,fail,now)
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function square(x,y) return 0x945F+x+64*y end
  local function terrain(x,y) return ram(0xA95F+x+64*y) end
  local actor,target=16,17
  local test,n=phase:match("^(%a+)(%d*)$")
  local family,x=table.unpack(assert(({
    snake={207,16},boar={213,16},beam={207,11},ten={213,11},eleven={213,11},
    rat={210,18},water={211,17},valley={211,17},detour={212,17},giant={212,17},
    dog={208,21},doglow={208,21},hen={214,21},henlow={214,21},
    cat={215,21},catlow={215,21},keyaki={217,21},
    seal={208,18},glare={214,18},growth={215,18},cap={215,18}
  })[test]))
  local rank=tonumber(n) or (test=="giant" and 4 or 1)
  local y=x==11 and 15 or 17
  local ally=x==18 and test~="rat"
  local spawned=false
  hook(0xC200E1,function()
    if now()>=1500 or ram(0)~=34 or ram(1)~=14 or ram(3)~=57 then return end
    if spawned or ram(4)~=1 or ram(0xD5EE)~=10 then return fail("unexpected Kid Tengu") end
    spawned=true
    if ally then set(0xD5EE,21) end -- apply Match Cave's native companion stats
    set(0,x) set(1,y) set(3,family) set(4,rank)
  end)
  if ally then
    hook(0x47384F,function()
      record("adjusted",ram(0xD5EE),ram(0x8601),ram(0x8615),ram(0x868D))
      set(0xD5EE,10) -- finish generating the original floor
    end)
    if test=="seal" or test=="glare" then
      hook(test=="seal" and 0x47371F or 0x47369F,function()
        -- Select the special move. Target selection and effects use game code.
        set(0,0) log("roll",ram(0))
      end)
    end
  end
  hook(0x4A4680,function() record("damage",ram(0),ram(2)) end)
  local function move(i,a,b)
    local src,dst=square(ram(0x85B5+i),ram(0x85C9+i)),square(a,b)
    if ram(src)~=i or ram(dst)~=128 or terrain(a,b)>=128 then return fail("bad placement") end
    set(src,128) set(dst,i) set(0x85B5+i,a) set(0x85C9+i,b) set(0x87BD+i,terrain(a,b))
  end
  at(1602,function()
    local src,dst=square(34,14),square(x,y)
    if not spawned or ram(src)~=actor or ram(dst)~=128 or ram(0x85B5+actor)~=x
       or ram(0x85C9+actor)~=y or ram(0x85C8)~=20 or ram(0x85DC)~=17
       or ram(0x85A1+actor)~=family or ram(0x8619+actor)~=rank or ram(0xD5EE)~=10 then
      return fail("unexpected encounter")
    end
    set(src,128) set(dst,actor)
    for i=0,18 do if i~=actor then set(0x86E1+i,140) end end
    set(0x8731+actor,0)
    if x~=21 then set(0x8604,200) set(0x8618,200) end
    if ally then
      if ram(0x85A1+target)~=56 then return fail("missing Bean Bandit") end
      set(0xD5EE,21)
      move(target,17,17)
      set(0x85F1+target,200) set(0x8605+target,200)
      set(0x8691+target,15) set(0x8731+target,0)
      if test=="cap" then set(0x85F1+actor,99) set(0x867D+actor,49) end
    elseif x==11 then
      -- Long clear row. Leave all terrain intact for the range comparisons.
      for i=12,32 do
        if ram(square(i,15))~=128 or terrain(i,15)>=128 then return fail("blocked lane") end
      end
      move(19,test=="ten" and 21 or 22,15)
    elseif x==17 and test~="giant" then
      set(0xA95F+18+64*17,0xB0)
      if test~="valley" then set(0xD5EE,21) end
    elseif x==21 and test~="keyaki" then
      set(0x85F1+actor,ram(0x8605+actor)//4+(test:match("low$") and 0 or 1))
    end
    record("spawn",family,rank,ram(0x85F1+actor),ram(0x8605+actor),ram(0xD5EE))
  end)
  for _,t in ipairs({1000,1170,1340,1750}) do press(t,"a") end
  local function position()
    local a,b=ram(0x85B5+actor),ram(0x85C9+actor)
    local c,d=ram(0x85C8),ram(0x85DC)
    if ram(square(a,b))~=actor or ram(square(c,d))~=19 then return fail("bad collision map") end
    record("position",ram(0xD3B0),c,d,a,b,ram(0x87BD+actor),ram(0x8604))
  end
  if x==21 then
    shot(1910,"talk",15,146,225,35)
    at(1920,function() record("talk",ram(0x85DD+actor),ram(0x85F1+actor)) end)
    return 1970
  elseif ally then
    local function stats()
      record("stats",ram(0x85F1+actor),ram(0x8605+actor),ram(0x867D+actor),
             ram(0x85F1+target),ram(0x8781+target),ram(0x8691+target),ram(0x86CD+target))
    end
    at(1650,stats) at(1780,stats) at(1980,stats)
    message(1910,"first")
    if test=="glare" then return 2010 end
    press(2150,"a") message(2260,"second") at(2290,stats)
    if test~="growth" then return 2310 end
    press(2340,"a") message(2440,"third") at(2490,stats)
    press(2530,"a") message(2630,"miss") at(2670,stats)
    return 2700
  elseif test=="rat" then
    local function sleepers()
      for i=0,18 do
        if i~=actor and ram(0x85F1+i)>0 then
          record("sleep",i,ram(0x87BD+i),ram(0x8731+i),ram(0x86E1+i))
        end
      end
    end
    press(2150,"a") message(2260,"attack") at(2310,sleepers)
    press(2340,"a") message(2370,"hit") at(2380,sleepers)
    message(2510,"alarm")
    return 2520
  elseif x==17 then
    at(1650,position) at(1910,position)
    at(1910,function() record("tile",terrain(18,17),ram(square(18,17))) end)
    press(2150,"a") at(2300,position)
    press(2340,"a") message(2440,"attack") at(2510,position)
    return 2530
  else
    at(1650,position) at(2010,position)
    if test=="eleven" then
      press(2150,"a") message(2260,"charge") at(2310,position)
      return 2330
    end
    message(1910,"strike")
    return 2040
  end
end
