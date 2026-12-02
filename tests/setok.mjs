// Первая синхронизация настроек: настройки с прошлого устройства главнее нового.
// node tests/setok.mjs <корень сайта>
import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2]||".";
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".js")?"text/javascript":f.endsWith(".woff2")?"font/woff2":"image/png"});r.end(fs.readFileSync(f));}).listen(8147);
const b=await chromium.launch({channel:"chrome",headless:true});
let fails=0; const ok=(n,v,x="")=>{if(!v)fails++;console.log(v?"OK  ":"FAIL",n,x);};

// сервер как Code.gs: один документ настроек, kept при более новом или first
let doc=null, delaySet=0;
const json=o=>({status:200,headers:{"access-control-allow-origin":"*","content-type":"application/json"},body:JSON.stringify(o)});
async function mock(c){await c.route("https://script.google.com/**",async r=>{const req=r.request();
  if(req.method()==="POST"){const bd=JSON.parse(req.postData());
    if(bd.settings){const st=bd.settings;if(doc&&(st.first||doc.updated>st.updated))return r.fulfill(json({ok:true,settings:true,kept:true}));doc={updated:st.updated,json:st.json};return r.fulfill(json({ok:true,settings:true}));}
    if(bd.photo)return r.fulfill(json({ok:true,photo:true}));
    return r.fulfill(json({ok:true,saved:1}));}
  if(req.url().includes("set=1")){if(delaySet)await new Promise(z=>setTimeout(z,delaySet));return r.fulfill(json({ok:true,settings:true,doc}));}
  if(req.url().includes("ph=1")||req.url().includes("photos"))return r.fulfill(json({ok:true,photos:[]}));
  return r.fulfill(json({ok:true,user:"Люда",orders:[]}));});}
const dev=async()=>{const c=await b.newContext({viewport:{width:1440,height:900}});await mock(c);const p=await c.newPage();const errs=[];p.on("pageerror",e=>errs.push(String(e).slice(0,200)));return {c,p,errs};};
const setVal=async(p,id,v)=>{await p.evaluate(([id,v])=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}));},[id,v]);};
const val=(p,id)=>p.evaluate(id=>document.getElementById(id).value,id);
const st=(p,k)=>p.evaluate(k=>JSON.parse(localStorage.getItem("p3dcalc")||"{}")[k],k);
const sync=async p=>{await p.evaluate(()=>sync());await p.waitForTimeout(700);};

// 1. Компьютер: сервер пуст, меняем тариф до синхронизации → уходит на сервер
const A=await dev(); delaySet=1500;
await A.p.goto("http://localhost:8147/index.html#k=abc"); await A.p.waitForTimeout(300);
await setVal(A.p,"tariff","9.9"); await A.p.waitForTimeout(2500);
ok("компьютер: тариф остался 9.9",await val(A.p,"tariff")==="9.9");
ok("компьютер: настройки ушли на пустой сервер",!!doc&&JSON.parse(doc.json).tariff==9.9,doc&&doc.json.slice(0,60));
ok("компьютер: флаг setok",await A.p.evaluate(()=>setOk()));
// правка после первой синхронизации уходит как обычно
delaySet=0; await setVal(A.p,"markup","77"); await A.p.waitForTimeout(400); await sync(A.p);
ok("компьютер: наценка 77 на сервере",JSON.parse(doc.json).markup==77);

// 2. Телефон: первый GET задержан, успели поменять тариф → после синхронизации значения с компьютера
const B=await dev(); delaySet=1500;
await B.p.goto("http://localhost:8147/index.html#k=abc"); await B.p.waitForTimeout(300);
await setVal(B.p,"tariff","1.1"); await B.p.waitForTimeout(200);
ok("телефон: до синхронизации правка не в очереди",!(await B.p.evaluate(()=>setQ)));
await B.p.waitForTimeout(2500);
ok("телефон: тариф с компьютера 9.9",await val(B.p,"tariff")==="9.9",await val(B.p,"tariff"));
ok("телефон: наценка с компьютера 77",await val(B.p,"markup")==="77",await val(B.p,"markup"));
ok("телефон: сохранено локально",(await st(B.p,"tariff"))==9.9);
ok("сервер не затёрт телефоном",JSON.parse(doc.json).tariff==9.9);
// после первой синхронизации правка телефона главная
delaySet=0; await setVal(B.p,"tariff","5.5"); await B.p.waitForTimeout(400); await sync(B.p);
ok("телефон: новая правка ушла на сервер",JSON.parse(doc.json).tariff==5.5);
await sync(A.p);
ok("компьютер: получил правку телефона",await val(A.p,"tariff")==="5.5",await val(A.p,"tariff"));

// 3. Гонка двух новых устройств на пустом сервере: второй first получает kept и берёт настройки первого
doc=null;
const C=await dev(), D=await dev();
await C.p.goto("http://localhost:8147/index.html#k=abc"); await D.p.goto("http://localhost:8147/index.html#k=abc");
await C.p.waitForTimeout(300);
await setVal(C.p,"tariff","3.3"); await setVal(D.p,"tariff","4.4"); await C.p.waitForTimeout(2600);
const first=JSON.parse(doc.json).tariff;
await sync(C.p); await sync(D.p);
ok("гонка: оба устройства на одном значении",await val(C.p,"tariff")===await val(D.p,"tariff")&&String(first)===await val(D.p,"tariff"),`${first} / ${await val(C.p,"tariff")} / ${await val(D.p,"tariff")}`);

// 4. Перезагрузка: флаг сохраняется, правка уходит сразу
await B.p.reload(); await B.p.waitForTimeout(1200);
ok("после перезагрузки флаг setok",await B.p.evaluate(()=>setOk()));

ok("без ошибок JS",[A,B,C,D].every(d=>!d.errs.length),[A,B,C,D].flatMap(d=>d.errs).join(" | "));
await b.close(); srv.close(); console.log(fails?`FAILS: ${fails}`:"ALL OK"); process.exit(fails?1:0);
