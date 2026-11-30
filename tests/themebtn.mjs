import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8163);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1280,height:900}})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8163/index.html"); await p.waitForTimeout(1800);
const box=s=>p.evaluate(s=>{const r=document.querySelector(s).getBoundingClientRect();return [Math.round(r.left*10)/10,Math.round(r.top*10)/10]},s);
let ok=true;
for(const s of ["#themeBtn","#ideasBtn","#newOrder"]){const a=await box(s);await p.hover(s);await p.waitForTimeout(400);const h=await box(s);const dx=Math.abs(h[0]-a[0]),dy=h[1]-a[1];
 const pass=dx<0.6&&dy<=0&&dy>=-1.6; if(!pass)ok=false; console.log(pass?"OK  ":"FAIL",s,"смещение при наведении: x",dx.toFixed(1),"y",dy.toFixed(1));}
await p.mouse.move(5,5); await p.waitForTimeout(300);
await p.click("#themeBtn"); await p.waitForTimeout(120);
const rot=await p.evaluate(()=>{const sv=document.querySelector("#themeBtn svg");return getComputedStyle(sv).animationName+" / "+getComputedStyle(sv).transform});
const spin=/tspin/.test(rot)&&!/none$/.test(rot.split("/")[1].trim())||/tspin/.test(rot);
console.log(spin?"OK  ":"FAIL","поворот значка темы идёт сразу после нажатия:",rot); if(!spin)ok=false;
await p.waitForTimeout(1500);
console.log(ok?"OK":"FAIL"); await b.close(); srv.close();
