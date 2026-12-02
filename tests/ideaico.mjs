// Значок идеи появляется вместе с карточкой (сеть медленная), строка «В категории» над значками не прыгает.
// node tests/ideaico.mjs <корень сайта> [папка для кадров]
import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2]||".", OUT=process.argv[3]||"";
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}
  const send=()=>{r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".js")?"text/javascript":f.endsWith(".woff2")?"font/woff2":f.endsWith(".svg")?"image/svg+xml":"image/png"});r.end(fs.readFileSync(f));};
  p.includes("/icons/line/")?setTimeout(send,350):send();}).listen(8149);
const b=await chromium.launch({channel:"chrome",headless:true});
let fails=0; const ok=(n,v,x="")=>{if(!v)fails++;console.log(v?"OK  ":"FAIL",n,x);};
const errs=[];
// 1. Идеи
{const c=await b.newContext({viewport:{width:390,height:844}}); const p=await c.newPage(); p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
 await p.goto("http://localhost:8149/index.html"); await p.waitForTimeout(1500);
 await p.click('[data-tab="guide"]'); await p.waitForTimeout(600); await p.evaluate(()=>{const b=[...document.querySelectorAll('[data-seg="rnd"]')].find(x=>x.tagName==="BUTTON");b&&b.click();}); await p.waitForTimeout(1500);
 await p.evaluate(()=>{window._ch=[];new MutationObserver(()=>{const e=document.querySelector("#rndCard .rnd-ico");if(e)window._ch.push({t:performance.now(),u:getComputedStyle(e).getPropertyValue("--ico").match(/url\(\"?([^)"]+)/)[1]});}).observe(document.getElementById("rndCard"),{childList:true});});
 for(let k=0;k<6;k++){await p.click("#rndBtn");await p.waitForTimeout(k<2?1200:900);}
 const res=await p.evaluate(()=>window._ch.map(c=>{const e=performance.getEntriesByType("resource").filter(x=>x.name.includes(c.u.split("?")[0]));const done=e.some(x=>x.responseEnd&&x.responseEnd<=c.t+1);return {u:c.u.split("/").pop(),done,ahead:e.length?Math.round(c.t-e[0].responseEnd):null};}));
 ok("идеи: значок загружен к показу карточки (6 нажатий)", res.length>=6&&res.every(r=>r.done), JSON.stringify(res));
 await c.close();}
// 2. Строка над значками в конструкторе открытки
for(const W of [390,1280]){const c=await b.newContext({viewport:{width:W,height:900}}); const p=await c.newPage(); p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
 await p.goto("http://localhost:8149/index.html"); await p.waitForTimeout(1200);
 await p.click('[data-tab="orders"]'); await p.waitForTimeout(500); await p.click(".orow .oname"); await p.waitForTimeout(500); await p.click("#omCard"); await p.waitForTimeout(1200);
 for(const t of ["content","look","color"]){if(await p.$("#cdLogos"))break;await p.click(`[data-ct="${t}"]`);await p.waitForTimeout(400);}
 const r=await p.evaluate(async()=>{const g=document.getElementById("cdLogos"),m=document.querySelector(".lgmeta");const top0=g.getBoundingClientRect().top,h0=m.offsetHeight;let maxd=0,maxh=0;
   for(const b of [...g.querySelectorAll("[data-logo]")].slice(0,400)){b.dispatchEvent(new MouseEvent("mouseover",{bubbles:true}));maxd=Math.max(maxd,Math.abs(g.getBoundingClientRect().top-top0));maxh=Math.max(maxh,Math.abs(m.offsetHeight-h0));}
   return {maxd,maxh,cnt:document.getElementById("lgCnt").getBoundingClientRect().height};});
 ok(`конструктор ${W}: сетка значков не сдвигается при наведении`, r.maxd<0.5&&r.maxh<0.5, JSON.stringify(r));
 if(OUT){fs.mkdirSync(OUT,{recursive:true});await p.evaluate(()=>{const g=document.getElementById("cdLogos");const b=[...g.querySelectorAll("[data-logo]")].find(x=>/Крючок/.test(x.title||x.getAttribute("aria-label")||""))||g.querySelector("[data-logo]");b.dispatchEvent(new MouseEvent("mouseover",{bubbles:true}));document.querySelector(".lgmeta").scrollIntoView({block:"center"});});await p.screenshot({path:path.join(OUT,`lgmeta-${W}.png`)});}
 await c.close();}
ok("нет ошибок JS", !errs.length, errs.join(" | "));
await b.close(); srv.close(); console.log(fails?`FAILS: ${fails}`:"ALL OK"); process.exit(fails?1:0);
