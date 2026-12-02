// Фото заказа v1.3: не меньше 1920×1080 (вертикальное 1080×1920), MozJPEG в потоке, бюджет 600 КБ,
// хранение в IndexedDB (переживает перезагрузку), перенос старых фото из localStorage, отправка на сервер.
// node tests/photo13.mjs <корень сайта> <папка с фото: land.jpg port.jpg wide.jpg small.jpg noisy.jpg> [папка для кадров]
import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2]||".", IN=process.argv[3], OUT=process.argv[4]||"";
const TYPES={".html":"text/html; charset=utf-8",".js":"text/javascript",".woff2":"font/woff2",".svg":"image/svg+xml",".wasm":"application/wasm",".png":"image/png"};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}
  r.writeHead(200,{"Content-Type":TYPES[path.extname(f)]||"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8151);
const b=await chromium.launch({channel:"chrome",headless:true});
let fails=0; const ok=(n,v,x="")=>{if(!v)fails++;console.log(v?"OK  ":"FAIL",n,x);};
const json=o=>({status:200,headers:{"access-control-allow-origin":"*","content-type":"application/json"},body:JSON.stringify(o)});
const errs=[];
const S={posts:[],reject:false};
async function mock(c){await c.route("https://script.google.com/**",async r=>{const req=r.request(),u=new URL(req.url());
  if(req.method()==="POST"){const bd=JSON.parse(req.postData());
    if(bd.photo){S.posts.push({id:bd.photo.id,len:(bd.photo.data||"").length,thumb:(bd.photo.thumb||"").length});return r.fulfill(json(S.reject?{ok:false,error:"bad_photo"}:{ok:true,photo:true}));}
    if(bd.settings)return r.fulfill(json({ok:true,settings:true,kept:true}));
    return r.fulfill(json({ok:true,saved:1}));}
  const q=Object.fromEntries(u.searchParams);
  if(q.all)return r.fulfill(json({ok:true,all:true,full:true,now:new Date().toISOString(),user:"Люда",orders:[],settings:{updated:"2026-12-01T10:00:00.000Z",json:"{}"},photos:[]}));
  return r.fulfill(json({ok:true}));});}

const info=p=>p.evaluate(async()=>{const id=String(omId),bl=photoBlob(id),i=await photoImg(photoLoad(id));const ti=await photoImg(photoThumb(id));return {engine:phEngine,kb:Math.round(bl.size/1024),w:i.naturalWidth,h:i.naturalHeight,thumb:!!ti&&Math.abs(ti.naturalWidth/ti.naturalHeight-i.naturalWidth/i.naturalHeight)<0.02&&Math.min(ti.naturalWidth,ti.naturalHeight)===Math.min(120,i.naturalWidth,i.naturalHeight),tw:ti&&ti.naturalWidth,th:ti&&ti.naturalHeight};});

// 1. Загрузка разных фото через окно заказа
const c=await b.newContext({viewport:{width:390,height:844}}); const p=await c.newPage(); p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
await p.goto("http://localhost:8151/index.html"); await p.waitForTimeout(1500);
await p.click('[data-tab="orders"]'); await p.waitForTimeout(400); await p.click(".orow .oname"); await p.waitForTimeout(500);
const want={land:[1920,1440],port:[1440,1920],wide:[1920,1080],small:[1280,960],noisy:[1920,1440]};
const res={};
for(const n of Object.keys(want)){
  const t0=Date.now(); await p.setInputFiles("#omPhotoFile",path.join(IN,n+".jpg"));
  await p.waitForFunction(()=>phEngine!=="",null,{timeout:60000}); const ms=Date.now()-t0;
  const r=await info(p); res[n]=r; await p.evaluate(()=>{phEngine="";});
  ok(`${n}: размер ${want[n].join("×")}, MozJPEG, ≤ 600 КБ`, r.w===want[n][0]&&r.h===want[n][1]&&r.engine.startsWith("mozjpeg")&&r.kb<=586&&r.thumb, JSON.stringify(r)+` ${ms} мс`);
  await p.waitForTimeout(300);
}
// сравнение движков при равном качестве (SSIM) — отдельным замером, см. README «Фото заказов»
// открытка рисуется с фото любой пропорции
await p.click("#omCard"); await p.waitForTimeout(1500);
if(OUT){fs.mkdirSync(OUT,{recursive:true});await p.screenshot({path:path.join(OUT,"card-photo.png")});}
const oid=await p.evaluate(()=>String(omId));
// 2. Перезагрузка: фото на месте (IndexedDB), localStorage не растёт
await p.reload(); await p.waitForTimeout(1500);
const after=await p.evaluate(async id=>{await phReady;const bl=photoBlob(id);let ls=0;for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);ls+=(localStorage.getItem(k)||"").length;}return {has:!!bl,kb:bl?Math.round(bl.size/1024):0,lsKB:Math.round(ls/1024),old:localStorage.getItem("p3dphotos")};},oid);
ok("после перезагрузки фото на месте, в localStorage только миниатюры", after.has&&after.lsKB<200&&!after.old, JSON.stringify(after));
await c.close();

// 3. Перенос старых фото из localStorage
{const c=await b.newContext({viewport:{width:390,height:844}}); const p=await c.newPage(); p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
 const small=fs.readFileSync(path.join(IN,"small.jpg")).toString("base64");
 await c.addInitScript(d=>{if(!sessionStorage.getItem("seeded")){sessionStorage.setItem("seeded","1");localStorage.setItem("p3dphotos",JSON.stringify({o_old:"data:image/jpeg;base64,"+d}));}},small);
 await p.goto("http://localhost:8151/index.html"); await p.waitForTimeout(1500);
 const r=await p.evaluate(async()=>{await phReady;return {has:!!photoBlob("o_old"),old:localStorage.getItem("p3dphotos")};});
 await p.reload(); await p.waitForTimeout(1200);
 const r2=await p.evaluate(async()=>{await phReady;return !!photoBlob("o_old");});
 ok("старое фото из localStorage перенесено в IndexedDB", r.has&&r.old===null&&r2, JSON.stringify(r)+" после перезагрузки "+r2);
 await c.close();}

// 4. Отправка на сервер: полный файл и миниатюра; старый скрипт (bad_photo) не ломает синхронизацию
{const c=await b.newContext({viewport:{width:390,height:844}}); await mock(c); const p=await c.newPage(); p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
 await c.addInitScript(()=>{if(!sessionStorage.getItem("s")){sessionStorage.setItem("s","1");localStorage.setItem("p3dsync","https://script.google.com/macros/s/X/exec");localStorage.setItem("p3dkey","k");localStorage.setItem("p3dlast","2026-12-01T10:00:00.000Z");}});
 await p.goto("http://localhost:8151/index.html"); await p.waitForTimeout(2500);
 await p.click('[data-tab="orders"]'); await p.waitForTimeout(400); await p.click(".orow .oname"); await p.waitForTimeout(500);
 // демо-заказы не отправляются: открываем настоящий
 await p.evaluate(()=>{closeModal($("ordModal"));const o={id:"o_t"+Date.now(),updated:new Date().toISOString(),date:"2026-12-02",name:"Тест фото",cost:10,sale:30,status:"В работе"};orders.unshift(o);saveOrders();renderOrders();openOrderModal(o);});
 await p.waitForTimeout(500); console.log("     заказ:",await p.evaluate(()=>String(omId)));
 S.reject=true; await p.setInputFiles("#omPhotoFile",path.join(IN,"noisy.jpg")); await p.waitForTimeout(6000);
 await p.evaluate(()=>sync()); await p.waitForTimeout(1500);
 const rej=S.posts.length, st=await p.evaluate(()=>({q:phQ.size,err:phErr,txt:(document.querySelector("#syncState")||{}).textContent||""}));
 S.reject=false; await p.evaluate(()=>{phBig.clear();}); await p.evaluate(()=>sync()); await p.waitForTimeout(2500);
 const last=S.posts[S.posts.length-1]||{}, q2=await p.evaluate(()=>phQ.size);
 ok("старый скрипт отклонил: фото ждёт в очереди, повторно не шлём каждые 30 с", rej===1&&st.q>=1&&st.err, `отправок ${rej}, ${JSON.stringify(st)}`);
 ok("новый скрипт: ушёл полный файл (base64 ≤ 1 100 000) и миниатюра, очередь пуста", last.len>200000&&last.len<=1100000&&last.thumb>500&&q2===0, JSON.stringify(last)+" очередь "+q2);
 await c.close();}

ok("нет ошибок JS", !errs.length, errs.join(" | "));
await b.close(); srv.close(); console.log(fails?`FAILS: ${fails}`:"ALL OK"); process.exit(fails?1:0);
