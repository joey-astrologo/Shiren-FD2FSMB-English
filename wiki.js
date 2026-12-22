"use strict";
const el = id => document.getElementById(id);
const pages = Array.from(document.querySelectorAll("main > section"));
const names = pages.map(p => p.querySelector("h1").textContent);
const esc = value => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const fold = value => String(value).toLowerCase().replace(/(\d),(?=\d)/g,"$1").replace(/[’']/g,"").trim();
const ref = (page, label) => '<a href="#'+page+'/'+encodeURIComponent(label)+'">'+esc(label)+'</a>';
const money = n => n.toLocaleString("en-US");
const catalog = [];
const filters = new Map();

// Render the same 12×12 ink patterns used on the English storefronts.
for (const icon of document.querySelectorAll("[data-sign]")) {
  const rows=guide.signs[icon.dataset.sign];
  const path=rows.map((row,y)=>Array.from(row,(px,x)=>px==="#"?"M"+x+" "+y+"h1v1h-1Z":"").join("")).join("");
  icon.innerHTML='<svg viewBox="0 0 12 12" aria-hidden="true" shape-rendering="crispEdges"><path fill="currentColor" d="'+path+'"/></svg>';
}

const routes = {
  "Impasse Valley": "Follow the road from Valley Inn to Waterfall Cave. Defeat the Mashoku Bug on 30F, go north to the exit and choose Go On. Rescuing the Golden Condor unlocks the guest’s extra challenges. The journal calls this clear “Returned from Table Mountain.”",
  "Food God Shrine": "Use meat to change form. Unlike Old Shrine, this dungeon has floor loot. From 16F onward, saying Yes to Naoki ends the run. Say No to keep exploring. On 16F–98F the reward is Face-First Warrior Meat. On 99F you earn a badge and either Guard Meat or Guard Dog Meat.",
  "Scroll Cave": "Use the Trapper Bracer to set traps. Talking to Gaibara can finish your run from 16F onward. On 16F–98F he gives you a Blessing Pot. On 99F you earn a badge and a Dividing Pot with ten slots. The pot may have an unidentified name in your bag. Gaibara can be absent even on 99F if the floor is too crowded.",
  "Final Problem": "Watch for Hiding Peetan every fifth floor from 15F. After leaving 99F, take the village stairs to register the clear. This unlocks Gara’s extra destinations and Kron’s Blessing at the Valley Inn sign.",
  "Fei's Extra": "An ascending challenge. Check Other → Info → Floor before stepping on a pitfall. On 2F you can fall back into a Monster House on 1F. From 15F, look for Hiding Peetan every fifth floor.",
  "Pot Cave": "Your level stays fixed. Prioritize equipment and consumables over fights for experience. Hiding Peetan can appear from 1F.",
  "10K Road": "Take the stairs on 99F within 10,000 turns. Budget roughly 100 turns per floor. Check your counter before detouring.",
  "No-Pickup Cave": "You cannot pick up items. Plan around what you can use on the ground. Hiding Peetan can appear as early as 1F.",
  "Golden Room": "Every fifth floor is a Trial Room where all foes have auras. Expect a single large Monster House on 99F. Pitfalls on these special floors push you up.",
  "Demon Cave": "Watch for fake stairs. Under the default rules enemies can hit traps and gear lacks random bonus seals. Expect Hiding Peetan every fifth floor from 15F."
};
const gifts = {"Food God Shrine": "Naoki", "Scroll Cave": "Gaibara"};
const challenges = {
  "Short dungeons 1": [
    ["Surala Rescue","Keep Surala alive. Her stats reset at each floor change. Her maximum HP scales with your level up to 51."],
    ["Match Cave","Three companions are chosen again on each floor. You can continue if one falls."],
    ["Dark Pit","Visibility is poor. Monsters can fight each other, but their levels stay fixed."],
    ["Hidden Mine","All corridors are hidden. Look for Soldier Ants from 1F."],
    ["Undying Valley","Dangerous monsters appear even on the early floors."],
    ["Spirit Stream","You keep dropping items. Watch out for fast Field Raiders from 1F."]],
  "Short dungeons 2": [
    ["Still Forest","No leveling up. Save resources for the descent."],
    ["Gold Cliff","Start with the Gitan Club and Gitan Shield. Track your balance after each exchange."],
    ["Cursed Land","Start with an Orichalcum Club and Plain Shield with negative upgrades and Curse seals."],
    ["Food City","Random monster meat lies on the floor. Powerful forms are rare."],
    ["Mt. Amnesia","Each floor change resets identification and custom item names. Keep your own notes."],
    ["Proving Ground","Enemy strength rises especially quickly as you descend."]],
  "Bring gear": [
    ["Sealed Room","Start at 10F. Climb the stairs on 5F to finish. Expect frequent spawns, auras and fake stairs."],
    ["Endless Inn","Your level determines the next floor. Descend from 99F at level 99 to clear it."]],
  "Classic dungeons": [
    ["Old Table Mt.","Classic layouts with Mild Balance mechanics. Bracers are unbreakable throughout the classic group."],
    ["Old Shrine","No floor loot. Bufoo’s Cleaver has a 50% chance to produce meat."],
    ["Old Scroll Cave","Your special Trapper Bracer reveals traps. Most traps survive use, except summon traps."],
    ["Old Final Test","Enemy base attack rises to 1.5× from 36F."]],
  "Practice": [["Trial Dojo","Prepare on 1F. Choose a start of 11F, 21F, 31F, 41F, 51F, 61F, 71F, 81F or 91F. Climb out eight floors later, from 19F through 99F. No Monster Houses or auras."]],
  "Special rules": [
    ["Test Floor","A repurposed test map with an unusual item selection."],
    ["Log Marsh","A visible maze with waterways. The wind blows on turn one. Traps always activate and break."],
    ["Mamul Cave","A large room full of Mamuls and traps. A Cave Mamul appears every five turns."],
    ["Four scrambled symbols","HP and damage displays are unreliable by design. The game uses a row of symbols for this option."],
    ["Spirit Pool","A waterway layout with no normal corridors or Spring traps."],
    ["New Test","Look for items reserved for this dungeon. See Changes in v2.48 for the ten additions."]]
};
const finish = {
  "Sealed Room":5, "Endless Inn":99, "Old Table Mt.":30,
  "Test Floor":10, "Log Marsh":5, "Mamul Cave":5, "Four scrambled symbols":10, "Spirit Pool":5, "New Test":3
};
const hazards = {
  "Pitfall":"Costs HP. You can stay on the same floor (Impasse Valley), drop to the next (Pot Cave) or return to the previous floor (Fei’s Extra). Check the Floor tab.",
  "Bear Trap":"Holds you in place for five turns. Four attempts to move after the trigger failed in the test.",
  "Spring":"Warps you to a different tile on the same floor.",
  "Poison Arrow":"Damages HP and reduces Power. A test hit cost 7 HP and 1 Power.",
  "Rust Trap":"Can weaken either a sword or a shield by one upgrade.",
  "Sleep Gas":"Puts Shiren to sleep for five turns.",
  "Mine":"Explodes and grills rice balls. At 15 HP, Shiren survived with 8.",
  "Trip Stone":"Knocks items from your bag onto nearby tiles. Recover them before leaving.",
  "Alarm Switch":"Wakes sleeping monsters across the floor.",
  "Summon Trap":"Calls monsters next to you. They can attack immediately.",
  "Big Room":"Opens the floor into one room. Look again for hidden stairs.",
  "Rice Ball":"Turns Shiren into a rice ball for ten turns.",
  "Spin Plate":"Confuses Shiren for ten turns.",
  "Hunger Trap":"Takes ten percentage points of Fullness, plus the normal turn cost.",
  "Mirage Gas":"Causes illusions for 25 turns on Shiren.",
  "Trap Maker":"Adds new traps on empty tiles and leaves existing traps in place.",
  "Falling Rock":"Damage bounds increase with level. The minimum is 5 plus half your level rounded down. The upper bound is 8 plus your level.",
  "Spoil Trap":"Soaks rice balls and turns them rotten. Grilled Rice Balls survive.",
  "Slow Trap":"Slows Shiren for 20 world turns. The triggering action takes two.",
  "Large Mine":"Without protection you keep one quarter of your HP, rounded down. Lethal at 3 HP or less. Also grills rice balls.",
  "Time Bomb":"The explosion comes on turn four. It can grill rice balls.",
  "Unequip Trap":"Knocks off equipped gear. Check your equipment before fighting again.",
  "Log Trap":"A log knocks you back and deals damage. A test hit cost 5 HP.",
  "No Pickup":"Stops you from picking up items. They stay on the ground.",
  "Vanish Trap":"Hides your real stats behind zeroes for 100 turns. A zero on the menu does not mean you lost all your HP.",
  "Monster Trap":"Turns items on the floor into monsters where they lie.",
  "Rage Trap":"Wakes monsters in the room and gives them auras.",
  "Curse Trap":"Curses a carried item. Even a Big Rice Ball can become inedible.",
  "Blind Trap":"Blinds Shiren for 25 turns.",
  "Gamara Switch":"Takes Gitan. For a chance at an Introduction Letter, start with at least 65,536 Gitan. After the loss, divide what remains by 65,536. The remainder must be at least 12,500. Starting with 200,000 alone is no guarantee."
};
const sources = {
  "Systems": [[43,"Changes"],[19,"Resonance"],[21,"Seals"],[20,"Mixed fusion"],[17,"Special houses"],[37,"Traps"],[28,"Monsters"],[55,"Meat"],[41,"Blessings and curses"]],
  "Items": [[30,"Swords"],[31,"Shields"],[33,"Bracers"],[35,"Arrows"],[32,"Herbs"],[26,"Scrolls"],[25,"Staffs"],[24,"Pots"],[36,"Food"],[34,"Prices"]],
  "Dungeons": [[42,"FAQ and entrances"],[56,"Dungeon list"],[44,"Table Mountain"],[48,"Food God Shrine"],[51,"Scroll Cave"],[47,"Final Problem"],[39,"Fei’s Extra"],[45,"10K Road"],[52,"Demon Cave"],[46,"Fei’s puzzles"]]
};
el("references").innerHTML = Object.entries(sources).map(([heading,links]) =>
  '<h3>'+heading+'</h3>'+links.map(([id,title]) => '<a href="https://w.atwiki.jp/hack_shiren/pages/'+id+'.html">'+title+'</a>').join(" · ")).join("");
const entrances = {
  "Impasse Valley": "Leave Valley Inn on foot to start the climb.",
  "Food God Shrine": 'Bamboo Village · <a href="#routes/@naoki">Finish Naoki’s quest and rescue the Condor</a>.',
  "Scroll Cave": 'Summit Town · <a href="#routes/@gaibara">Finish Gaibara’s pot quest and rescue the Condor</a>.',
  "Final Problem": 'Valley Inn · <a href="#routes/@final">Meet Fei’s four requirements</a>.'
};
el("route-list").innerHTML = Object.entries(guide.floors).map(([title,levels],i) => {
  const access = entrances[title] ?? 'Valley Inn · <a href="#routes/@cart">Take Gara’s cart after clearing Final Problem</a>.';
  const warning = gifts[title] ? '<aside><b>Leave one bag slot free before talking to '+gifts[title]+'.</b> With all 20 slots full, the clear counts but you lose the gift.</aside>' : "";
  return '<article id="dungeon-'+(i+1)+'"><h3>'+ref("floors",title)+' <small>Up to '+levels.length+'F</small></h3><p><b>Entrance</b> · '+access+'</p>'+warning+'<p>'+routes[title]+'</p></article>';
}).join("");
el("extras").innerHTML = Object.entries(challenges).map(([group,list]) =>
  '<h3>'+group+'</h3><dl>'+list.map(([name,text])=>{
    const goal = group==="Practice" ? "" : " · "+(finish[name] ?? (group==="Classic dungeons" ? 99 : 30))+"F";
    return '<dt id="guest-'+fold(name).replaceAll(" ","-")+'">'+name+goal+'</dt><dd>'+text+'</dd>';
  }).join("")+'</dl>').join("");
el("exhibits").innerHTML = guide.items.filter(i=>i[8]).map(i=>'<article><b>'+ref("items",i[0])+'</b> · '+esc(i[2])+'</article>').join("");
function rates(id, heads, rows) {
  el(id).innerHTML='<div class="scroll" tabindex="0"><table><thead><tr>'+
    heads.map(h=>'<th scope="col">'+h+'</th>').join("")+'</tr></thead><tbody>'+
    rows.map(row=>'<tr>'+row.map((v,i)=>'<td data-label="'+heads[i]+'">'+esc(v)+'</td>').join("")+'</tr>').join("")+
    '</tbody></table></div>';
}
rates("chances",["Copies","Sleep / Daze","Blind / Mirage","Sword Seal","Sword Slow","Shield Seal","Shield Slow"],
      guide.chances.map(([sleep,blind,sword,shield],i)=>[(i+1)+(i?" copies":" copy"),sleep,blind,...sword,...shield]));
rates("hex",["Hex effect","Sword","Shield"],guide.hexRates.map((pair,i)=>
  [["Sleep","Daze","Blind","Mirage","Slow","Seal"][i],...pair.map(n=>(100*n/64)+"%")]));

// Keep long articles searchable by heading, destination and guest choice.
for (const section of pages) {
  if (section.id==="search") continue;
  let entry;
  for (const part of section.children) {
    if (part.matches("h1,h2,h3")) {
      const heading=part.textContent.trim();
      if(part.tagName!=="H1"&&!part.id) part.id=section.id+"-"+fold(heading).replace(/[^a-z0-9]+/g,"-");
      entry=[heading,section.id,"",heading,"",part.id];
      catalog.push(entry);
    } else if (part.id==="route-list" || part.id==="extras") {
      for(const node of part.querySelectorAll("article,dt")){
        const title=node.querySelector("a")?.textContent || node.textContent.split(" · ")[0];
        const text=node.matches("dt") ? node.nextElementSibling.textContent : node.textContent;
        catalog.push([title,section.id,"",title+" "+text,"",node.id]);
      }
    } else if(entry && !part.matches(".jump")){
      entry[3]+=" "+part.textContent;
    }
  }
}
function table(id, heads, rows, format, facet, caption) {
  const panel = el(id), page = panel.closest("section").id;
  const choices = facet ? [...new Set(rows.map(facet))] : [];
  panel.className="panel";
  panel.innerHTML = '<div class="filter"><input type="search" aria-label="Filter '+caption+'" placeholder="Filter '+caption+'">'+
    (facet ? '<select aria-label="Choose category"><option value="">All groups</option>'+choices.map(g=>'<option>'+esc(g)+'</option>').join("")+'</select>' : "")+
    '<small aria-live="polite"></small></div><div class="scroll" tabindex="0" role="region" aria-label="'+caption+'"><table><thead><tr>'+
    heads.map(h=>'<th scope="col">'+h+'</th>').join("")+'</tr></thead><tbody></tbody></table></div>';
  const input=panel.querySelector("input"), select=panel.querySelector("select"), body=panel.querySelector("tbody");
  const records=rows.map(row=>{
    const title=page==="combos" ? row.slice(0,3).filter(Boolean).join(" + ") : row[0], group=facet?facet(row):"";
    const text=row.filter(x=>x!==null && typeof x!=="boolean").join(" ")+(id==="inventory"&&row[8]?" New Test":"");
    const detail=page==="fusion" ? title+" + "+row[2]+" → "+row[4] : title;
    const term=page==="fusion" ? [title,row[2],row[4]].join(" ") : page==="combos" ? row.slice(0,3).join(" ") : title;
    catalog.push([detail,page,term,text,group,id]);
    const data=format(row).map((v,i)=>'<td data-label="'+esc(heads[i])+'">'+v+'</td>').join("");
    return {text:fold(text),title:fold(title),group,html:"<tr>"+data+"</tr>"};
  });
  function refresh(){
    panel.querySelector(".scroll").scrollTop=0;
    const q=fold(input.value), terms=q.split(/\s+/);
    const shown=records.filter(row=>(!select||!select.value||row.group===select.value)&&terms.every(t=>row.text.includes(t)));
    if(q) shown.sort((a,b)=>Number(b.title===q)-Number(a.title===q));
    body.innerHTML=shown.map(row=>row.html).join("")||'<tr><td colspan="'+heads.length+'">No matches. Try a shorter name or another group.</td></tr>';
    panel.querySelector("small").textContent=shown.length+" / "+rows.length;
  }
  function filter(text){input.value=text;if(select) select.value="";refresh();}
  input.oninput=refresh;
  if(select) select.onchange=refresh;
  filters.set(id,{filter,panel,page});
  refresh();
}
const bold = s => "<b>"+esc(s)+"</b>";
const condition = (s,c) => esc(s)+(c?'<em>'+esc(c)+'</em>':"");
function price(name,base,index){
  if(name==="Monster Meat") return '<a href="#monsters/@forms">By form</a>';
  const steps=guide.increments[name];
  return money(base)+(steps?'<small>+'+money(steps[index])+' per step</small>':"");
}
table("inventory",["Item","Group","Buy","Sell","Effect","Built-in seals","Slots"],guide.items,
  ([n,g,t,b,s,a,k,spell,newItem])=>[bold(n)+(newItem?"<em>New Test only</em>":"")+
    (spell?'<small><a href="#spells/'+encodeURIComponent(n)+'">Write '+esc(spell.split(" ")[0])+'</a></small>':""),
    g,price(n,b,0),price(n,s,1),esc(t),esc(a)||"—",k??"—"],r=>r[1],"items");
table("spellbook",["Result","Write one","Effect"],guide.items.filter(r=>r[7]).map(r=>[r[0],r[7],r[2]]),
  ([n,spell,t])=>[esc(n),spell.split(" ").map(v=>'<code>'+esc(v)+'</code>').join(" "),esc(t)],null,"spells");
table("recipes",["First","Second","Result","Effect"],guide.recipes,
  ([a,b,c,d,e,f])=>[condition(a,b),condition(c,d),bold(e),esc(f)||"—"],r=>r[6],"recipes");
table("abilities",["Seal","Gear","Effect","Buy +","Sell +"],guide.seals,
  ([n,g,t,b,s])=>[bold(n),g,esc(t),money(b),money(s)],r=>r[1],"seals");
table("pairs",["Sword","Shield","Bracer","Resonance"],guide.combos,
  r=>r.map(t=>esc(t)||"—"),null,"pairs");
table("bestiary",["Name","Rank","HP","Atk","Def","EXP","Weak to"],guide.monsters,
  ([n,f,r,h,a,d,x,w])=>[bold(n)+'<small>'+ref("tactics",f)+'</small>',r,h,a,d,money(x),esc(w)||"—"],r=>r[1],"monsters");
table("meat",["Meat","Rank","Source","Attack +","Defense +","Buy","Sell"],guide.meat,
  ([name,rank,source,attack,defense,buy,sell])=>[bold(name),rank??"—",source,attack,defense,money(buy),money(sell)],r=>r[2],"meat");
table("houses",["House","Monster families"],guide.houses,r=>r.map(esc),null,"houses");
table("family-notes",["Family","Ranks","Field notes"],guide.tactics,
  ([family,ranks,note])=>[ref("monsters",family),esc(ranks),esc(note)],null,"families");
table("traps",["Trap","What to expect"],guide.traps.map(n=>[n,hazards[n]]),r=>[bold(r[0]),esc(r[1])],null,"traps");

const dungeon=el("dungeon"), floor=el("floor"), query=el("query");
dungeon.innerHTML=Object.keys(guide.floors).map(n=>"<option>"+esc(n)+"</option>").join("");
function drawFloor(name,number){
  dungeon.value=Object.hasOwn(guide.floors,name)?name:Object.keys(guide.floors)[0];
  const levels=guide.floors[dungeon.value];
  floor.max=levels.length;
  const index=Math.min(levels.length,Math.max(1,parseInt(number,10)||1));
  floor.value=index;
  el("prev").disabled=index===1;
  el("next").disabled=index===levels.length;
  el("floor-list").innerHTML='<h2>'+esc(dungeon.value)+' · '+index+'F</h2><p>Regular encounters · '+levels.length+' floors in this table</p><div class="tiles">'+
    levels[index-1].map(s=>ref("monsters",s)).join("")+'</div>';
}
function goFloor(n){
  const hash="#floors/"+encodeURIComponent(dungeon.value)+"/"+Math.max(1,Math.min(Number(floor.max),parseInt(n,10)||1));
  if(location.hash===hash) drawFloor(dungeon.value,n);
  else location.hash=hash;
}
dungeon.onchange=()=>goFloor(1);
floor.onchange=()=>goFloor(floor.value);
floor.onkeydown=e=>{if(e.key==="Enter")goFloor(floor.value);};
el("next").onclick=()=>goFloor(+floor.value+1);
el("prev").onclick=()=>goFloor(+floor.value-1);

function show(page){
  for(const section of pages) section.hidden=section.id!==page;
  for(const link of document.querySelectorAll("nav a")){
    if(link.hash==="#"+page) link.setAttribute("aria-current","page");
    else link.removeAttribute("aria-current");
  }
  document.title=el(page).querySelector("h1").textContent+" · FD2FSMB v2.48";
}
const toggle=el("toggle"), chapters=el("chapters");
function menu(open){
  chapters.classList.toggle("open",open);
  toggle.setAttribute("aria-expanded",String(open));
}
toggle.onclick=()=>menu(!chapters.classList.contains("open"));
function route(){
  menu(false);
  let parts;
  try { parts=location.hash.slice(1).split("/").map(decodeURIComponent); }
  catch { parts=[]; }
  let [page,value="",n]=parts;
  if(!pages.some(p=>p.id===page)||page==="search") page="start";
  query.value="";
  show(page);
  if(page==="floors") drawFloor(value,n);
  let target;
  if(value.startsWith("@")){
    const anchor=el(value.slice(1));
    if(anchor && el(page).contains(anchor)) target=anchor;
    value="";
  }
  for(const [id,entry] of filters){
    if(entry.page!==page) continue;
    const active = n ? n===id : id!=="houses" && id!=="meat";
    entry.filter(active?value:"");
    if(active && value) target=entry.panel;
  }
  if(target) target.scrollIntoView();
  else window.scrollTo(0,0);
}
query.oninput=()=>{
  menu(false);
  const q=fold(query.value);
  if(!q) return route();
  const matches=catalog.filter(([name,page,key,text])=>q.split(/\s+/).every(t=>fold(name+" "+text).includes(t)));
  matches.sort((a,b)=>Number(fold(b[0]).startsWith(q))-Number(fold(a[0]).startsWith(q)));
  const seen=new Set();
  show("search");
  el("results").innerHTML=matches.map(([name,page,key,text,group,id])=>{
    const hash="#"+page+(key?"/"+encodeURIComponent(key)+"/"+id:id?"/@"+encodeURIComponent(id):"");
    if(seen.has(hash+name+group))return "";
    seen.add(hash+name+group);
    return '<a href="'+hash+'"><b>'+esc(name)+'</b><small>'+esc(names[pages.indexOf(el(page))])+(group?" · "+esc(group):"")+'</small></a>';
  }).join("")||"<p>No matches. Try a monster family, a shorter item name or a spell.</p>";
  window.scrollTo(0,0);
};
document.addEventListener("keydown",event=>{
  if(event.key==="/"&&!event.ctrlKey&&!event.metaKey&&!/INPUT|SELECT/.test(event.target.tagName)){
    event.preventDefault();query.focus();
  }
  if(event.key==="Escape"&&chapters.classList.contains("open")){menu(false);toggle.focus();}
  if(event.key==="Escape"&&query.value){route();query.focus();}
});
document.addEventListener("click",event=>{
  if(!event.target.closest("nav,#toggle")) menu(false);
  const a=event.target.closest('a[href^="#"]');
  if(a && a.hash===location.hash){event.preventDefault();route();}
});
document.querySelector(".skip").onclick=e=>{e.preventDefault();el("main").focus();};
window.addEventListener("hashchange",route);
route();
