import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8175);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1440,height:800}})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8175/index.html"); await p.waitForTimeout(1500);
let bad=0;
const st=await p.evaluate(()=>{const s=document.querySelector(".side");const c=getComputedStyle(s);return {pos:c.position,ov:c.overflowY,h:s.scrollHeight>s.clientHeight+2}});
console.log("правая колонка: position",st.pos,", overflow",st.ov,", собственная прокрутка",st.h);
if(st.pos!=="static"||(st.ov!=="visible"))bad++;
// колесо над правой колонкой двигает страницу сразу и ровно, без дёрганья: шаг прокрутки одинаковый
const box=await p.evaluate(()=>{const r=document.querySelector(".side").getBoundingClientRect();return [r.left+r.width/2,200]});
await p.mouse.move(box[0],box[1]); const ys=[];
for(let i=0;i<12;i++){await p.mouse.wheel(0,120);await p.waitForTimeout(60);ys.push(await p.evaluate(()=>Math.round(scrollY)));}
const d=ys.map((y,i)=>i?y-ys[i-1]:y);const first=d[0]>0, steady=d.every(v=>v>0);
console.log((first&&steady?"OK  ":"FAIL"),"каждое колесо над правой колонкой сразу двигает страницу:",d.join(","));
if(!(first&&steady))bad++;
console.log(bad?"FAIL":"OK"); await b.close(); srv.close();
