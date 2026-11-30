import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8159);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1280,height:900}})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8159/index.html"); await p.waitForTimeout(3000);
await p.click('[data-tab="print"]'); await p.waitForTimeout(2200);
const sel=".payback .pb,.rows .row,.fbody .crow,.fbig>div,.gt tbody tr";
await p.evaluate(s=>{window.__min=1;window.__run=true;const f=()=>{document.querySelectorAll(s).forEach(e=>{if(e.offsetParent){const o=+getComputedStyle(e).opacity;if(o<window.__min)window.__min=o}});if(window.__run)requestAnimationFrame(f)};f()},sel);
for(const v of ["60","70","80"]){await p.fill("#weight",v);await p.waitForTimeout(250);}
await p.click("#weight ~ .st button:last-child"); await p.waitForTimeout(400);
const mn=await p.evaluate(()=>{window.__run=false;return window.__min});console.log((mn>=0.99?"OK  ":"FAIL"),"блоки не исчезают при смене значений, мин. непрозрачность:",mn);
await p.fill("#weight","95"); await p.waitForTimeout(100); const bp=await p.evaluate(()=>document.querySelector("#weight").closest(".inp").classList.contains("bump"));console.log(bp?"OK  ":"FAIL","микроанимация смены значения в поле:",bp);
// смена вкладки всё ещё анимируется
await p.click('[data-tab="knit"]'); await p.waitForTimeout(60);
const an=await p.evaluate(()=>getComputedStyle(document.querySelector("#pane-knit .panel")).animationName);console.log(an==="rise"?"OK  ":"FAIL","смена вкладки анимируется:",an);
await b.close(); srv.close();
