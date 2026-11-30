import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8176);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1440,height:800}})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8176/index.html"); await p.waitForTimeout(1500);
let bad=0; const ok=(n,c,v="")=>{if(!c)bad++;console.log(c?"OK  ":"FAIL",n,v);};
const q=sel=>p.evaluate(sel=>{const e=document.querySelector(sel);return {st:Math.round(e.scrollTop),max:e.scrollHeight-e.clientHeight,y:Math.round(scrollY),h:e.clientHeight}},sel);
// поднять страницу так, чтобы колонки встали на место (залипли)
await p.evaluate(()=>{const g=document.querySelector(".grid");window.scrollTo(0,g.getBoundingClientRect().top+scrollY-116)}); await p.waitForTimeout(400);
const L=".colmain", Rr=".side";
const l0=await q(L), r0=await q(Rr);
ok("обе колонки имеют собственную прокрутку",l0.max>50&&r0.max>50,`левая ${l0.max}px, правая ${r0.max}px`);
const pos=async sel=>p.evaluate(s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left+r.width/2,r.top+Math.min(300,r.height/2)]},sel);
// колесо над ЛЕВОЙ: крутится левая, страница и правая стоят
let pl=await pos(L); await p.mouse.move(pl[0],pl[1]); for(let i=0;i<5;i++){await p.mouse.wheel(0,120);await p.waitForTimeout(50);}
const l1=await q(L), r1=await q(Rr); ok("колесо над левой: левая крутится, страница и правая стоят",l1.st>l0.st&&l1.y===l0.y&&r1.st===r0.st,`левая ${l0.st}→${l1.st}, страница ${l0.y}→${l1.y}, правая ${r0.st}→${r1.st}`);
// колесо над ПРАВОЙ
let pr=await pos(Rr); await p.mouse.move(pr[0],pr[1]); for(let i=0;i<5;i++){await p.mouse.wheel(0,120);await p.waitForTimeout(50);}
const l2=await q(L), r2=await q(Rr); ok("колесо над правой: правая крутится, страница и левая стоят",r2.st>r1.st&&r2.y===r1.y&&l2.st===l1.st,`правая ${r1.st}→${r2.st}, страница ${r1.y}→${r2.y}, левая ${l1.st}→${l2.st}`);
// до конца правой и дальше: страница поедет
for(let i=0;i<60;i++){await p.mouse.wheel(0,200);await p.waitForTimeout(25);}
const r3=await q(Rr); ok("правая дошла до края, затем поехала страница",r3.st>=r3.max-2&&r3.y>r2.y,`правая ${r3.st}/${r3.max}, страница ${r2.y}→${r3.y}`);
console.log(bad?"FAIL":"OK"); await b.close(); srv.close();
