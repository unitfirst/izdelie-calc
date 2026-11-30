import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8150);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1280,height:900}})).newPage();
await p.goto("http://localhost:8150/index.html"); await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{const out=[];document.querySelectorAll(".inp").forEach(e=>{if(!e.offsetParent||!e.querySelector(".st"))return;const i=e.querySelector("input"),sp=e.querySelector("span:not(.st)"),st=e.querySelector(".st");
 const rg=document.createRange();rg.selectNodeContents(sp||i);const cy=x=>{const b=x.getBoundingClientRect();return b.top+b.height/2};
 // середина строки текста значения: по инпуту
 const ib=i.getBoundingClientRect(),sb=sp?sp.getBoundingClientRect():null,tb=st.getBoundingClientRect(),eb=e.getBoundingClientRect();
 out.push({input:Math.round((ib.top+ib.bottom)/2*10)/10,unit:sb?Math.round((sb.top+sb.bottom)/2*10)/10:null,step:Math.round((tb.top+tb.bottom)/2*10)/10,line:Math.round(eb.bottom*10)/10});});return out});
const d=r.map(x=>({dUnit:x.unit==null?0:+(x.unit-x.input).toFixed(1),dStep:+(x.step-x.input).toFixed(1)}));
console.log("полей:",d.length,"| сдвиг единицы от значения, px:",[...new Set(d.map(x=>x.dUnit))],"| сдвиг степпера, px:",[...new Set(d.map(x=>x.dStep))]);
await b.close(); srv.close();
