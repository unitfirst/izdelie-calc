// Синхронизация одним запросом: экран первого входа, дельта по since, плашка «Обновляю», ошибка, старый скрипт.
// node tests/syncall.mjs <корень сайта> [папка для кадров]
import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2]||".", OUT=process.argv[3]||"";
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".js")?"text/javascript":f.endsWith(".woff2")?"font/woff2":f.endsWith(".svg")?"image/svg+xml":"image/png"});r.end(fs.readFileSync(f));}).listen(8148);
const b=await chromium.launch({channel:"chrome",headless:true});
let fails=0; const ok=(n,v,x="")=>{if(!v)fails++;console.log(v?"OK  ":"FAIL",n,x);};
const json=o=>({status:200,headers:{"access-control-allow-origin":"*","content-type":"application/json"},body:JSON.stringify(o)});
// сервер как новый Code.gs
const S={orders:{},settings:{updated:"2026-12-01T10:00:00.000Z",json:JSON.stringify({tariff:7.77})},delay:0,fail:false,old:false,gets:[]};
const iso=()=>new Date().toISOString();
S.orders.o1={o:{id:"o1",updated:"2026-12-01T09:00:00.000Z",date:"2026-12-01",name:"Зайка с ноутбука",cost:100,sale:300,status:"В работе"},srv:"2026-12-01T09:00:00.000Z"};
async function mock(c){await c.route("https://script.google.com/**",async r=>{const req=r.request(),u=new URL(req.url());
  if(S.delay)await new Promise(z=>setTimeout(z,S.delay));
  if(S.fail)return r.fulfill({status:500,body:"err"});
  if(req.method()==="POST"){const bd=JSON.parse(req.postData());
    if(bd.settings){const st=bd.settings,d=S.settings;if(d&&(st.first||d.updated>st.updated))return r.fulfill(json({ok:true,settings:true,kept:true}));S.settings={updated:st.updated,json:st.json};return r.fulfill(json({ok:true,settings:true}));}
    if(bd.photo)return r.fulfill(json({ok:true,photo:true}));
    (bd.orders||[]).forEach(o=>{const ex=S.orders[o.id];if(!ex||o.updated>=ex.o.updated)S.orders[o.id]={o,srv:iso()};});
    return r.fulfill(json({ok:true,saved:1}));}
  S.gets.push(u.search);
  const q=Object.fromEntries(u.searchParams);
  if(q.all&&!S.old){const from=q.since?new Date(Date.parse(q.since)-120000).toISOString():"";
    const list=Object.values(S.orders).filter(x=>!from||x.srv>from).map(x=>x.o);
    return r.fulfill(json({ok:true,all:true,full:!from,now:iso(),user:"Люда",orders:list,settings:S.settings,photos:[]}));}
  if(q.set)return r.fulfill(json({ok:true,settings:true,doc:S.settings}));
  if(q.ph)return r.fulfill(json({ok:true,photos:true,list:[]}));
  return r.fulfill(json({ok:true,user:"Люда",orders:Object.values(S.orders).map(x=>x.o)}));});}
const ctx=await b.newContext({viewport:{width:390,height:844}}); await mock(ctx);
const p=await ctx.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
const vis=id=>p.evaluate(id=>{const e=document.getElementById(id);return !!e&&!e.hidden&&getComputedStyle(e).display!=="none";},id);
const shot=async n=>{if(OUT){fs.mkdirSync(OUT,{recursive:true});await p.screenshot({path:path.join(OUT,n+".png")});}};
const ids=()=>p.evaluate(()=>JSON.parse(localStorage.getItem("p3dorders")||"[]").map(o=>o.id));

// 1. Первый вход, Таблица отвечает 1,5 с: экран загрузки, потом настройки и заказы с сервера
S.delay=1500;
await p.goto("http://localhost:8148/index.html#k=abc"); await p.waitForTimeout(400);
ok("1. экран первого входа виден", await vis("bootCover"));
await shot("boot-390-light");
ok("1. плашка «Обновляю» не дублирует экран", !(await vis("syncPill")));
await p.waitForTimeout(6000);
ok("1. экран скрыт после загрузки", !(await vis("bootCover")));
ok("1. тариф с сервера", (await p.evaluate(()=>document.getElementById("tariff").value))==="7.77", await p.evaluate(()=>document.getElementById("tariff").value));
ok("1. заказ с сервера", (await ids()).includes("o1"), JSON.stringify(await ids()));
ok("1. первый запрос all=1 без since", S.gets[0].includes("all=1")&&!S.gets[0].includes("since"), S.gets[0]);
ok("1. since сохранён", !!(await p.evaluate(()=>JSON.parse(localStorage.getItem("p3dsince")||'""'))));
const nGets=S.gets.length;
ok("1. за синхронизацию 1 GET (без set/ph)", S.gets.every(g=>!g.includes("set=1")&&!g.includes("ph=1")), JSON.stringify(S.gets));

// 2. Повторный вход: без экрана, запрос с since, плашка при долгом ответе
S.delay=1200;
await p.reload(); await p.waitForTimeout(700);
ok("2. повторный вход без экрана", !(await vis("bootCover")));
ok("2. плашка «Обновляю» видна при долгом ответе", await vis("syncPill"));
await shot("pill-390");
await p.waitForTimeout(2500);
ok("2. плашка скрыта", !(await vis("syncPill")));
ok("2. дельта: запрос с since", S.gets.slice(nGets).some(g=>g.includes("since=")), JSON.stringify(S.gets.slice(nGets)));

// 3. Другое устройство добавило заказ: приходит в дельте, тост
S.delay=0;
S.orders.o2={o:{id:"o2",updated:iso(),date:"2026-12-02",name:"Ваза с телефона",cost:50,sale:200,status:"В работе"},srv:iso()};
await p.evaluate(()=>sync()); await p.waitForTimeout(800);
ok("3. новый заказ пришёл", (await ids()).includes("o2"), JSON.stringify(await ids()));
ok("3. тост об изменениях", await p.evaluate(()=>{const t=document.getElementById("toast");return !t.hidden&&/Таблиц/.test(t.textContent);}));
// старый заказ (srv давно) не пришёл в дельте, но остался на устройстве
ok("3. старые заказы на месте", (await ids()).includes("o1"));

// 4. Удаление на другом устройстве приходит надгробием
S.orders.o2={o:{id:"o2",updated:iso(),deleted:true},srv:iso()};
await p.evaluate(()=>sync()); await p.waitForTimeout(800);
ok("4. удалённый заказ исчез", !(await ids()).includes("o2"), JSON.stringify(await ids()));

// 5. Первый вход без связи: экран ошибки, «Продолжить без синхронизации» закрывает
const c2=await b.newContext({viewport:{width:1440,height:900}}); await mock(c2); const p2=await c2.newPage(); p2.on("pageerror",e=>errs.push(String(e).slice(0,200)));
S.fail=true;
await p2.goto("http://localhost:8148/index.html#k=abc"); await p2.waitForTimeout(1200);
const v2=id=>p2.evaluate(id=>{const e=document.getElementById(id);return !!e&&!e.hidden&&getComputedStyle(e).display!=="none";},id);
ok("5. экран ошибки", await v2("bootCover")&&await v2("bootAct")&&/Не получилось|Нет сети/.test(await p2.textContent("#bootTitle")), await p2.textContent("#bootTitle"));
if(OUT)await p2.screenshot({path:path.join(OUT,"boot-error-1440.png")});
S.fail=false; await p2.click("#bootRetry"); await p2.waitForTimeout(1000);
ok("5. «Повторить» загружает и скрывает экран", !(await v2("bootCover")));
S.fail=true; await p2.waitForTimeout(1500);
await p2.evaluate(()=>{["p3dlast","p3dsince","p3dfull"].forEach(k=>localStorage.removeItem(k));});
await p2.reload(); await p2.waitForTimeout(1200);
ok("5. после сброса снова экран ошибки", await v2("bootAct"), String(await p2.evaluate(()=>localStorage.getItem("p3dlast"))));
await p2.click("#bootSkip",{timeout:3000}).catch(()=>{});
ok("5. «Продолжить без синхронизации» закрывает", !(await v2("bootCover")));
S.fail=false;

// 6. Старый скрипт без all=1: прежний путь отдельными запросами
const c3=await b.newContext(); await mock(c3); const p3=await c3.newPage(); p3.on("pageerror",e=>errs.push(String(e).slice(0,200)));
S.old=true; const g0=S.gets.length;
await p3.goto("http://localhost:8148/index.html#k=abc"); await p3.waitForTimeout(1500);
ok("6. старый скрипт: заказы пришли", (await p3.evaluate(()=>JSON.parse(localStorage.getItem("p3dorders")||"[]").map(o=>o.id))).includes("o1"));
ok("6. старый скрипт: настройки отдельным запросом", S.gets.slice(g0).some(g=>g.includes("set=1")));
ok("6. экран скрыт", !(await p3.evaluate(()=>!document.getElementById("bootCover").hidden)));

// 7. Тёмная тема: кадр экрана
if(OUT){const c4=await b.newContext({viewport:{width:390,height:844},colorScheme:"dark"});await mock(c4);const p4=await c4.newPage();S.old=false;S.delay=3000;await p4.goto("http://localhost:8148/index.html#k=abc");await p4.waitForTimeout(500);await p4.screenshot({path:path.join(OUT,"boot-390-dark.png")});S.delay=0;}

ok("нет ошибок JS", !errs.length, errs.join(" | "));
await b.close(); srv.close();
console.log(fails?`FAILS: ${fails}`:"ALL OK"); process.exit(fails?1:0);
