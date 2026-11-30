import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8166);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1440,height:700}})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8166/index.html"); await p.waitForTimeout(1500);
await p.evaluate(()=>window.scrollTo(0,600)); await p.waitForTimeout(300);
const bb=await p.evaluate(()=>{const r=document.querySelector(".side").getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}});
await p.mouse.move(bb.x,bb.y);
for(let i=0;i<40;i++){await p.mouse.wheel(0,300);await p.waitForTimeout(40);}   // доскроллить колонку до конца и дальше
const r=await p.evaluate(()=>{const s=document.querySelector(".side");return {colEnd:Math.abs(s.scrollTop+s.clientHeight-s.scrollHeight)<2,page:Math.round(scrollY),pageMax:document.documentElement.scrollHeight-innerHeight}});
console.log((r.colEnd&&r.page>600?"OK  ":"FAIL"),"колонка дошла до края, страница поехала дальше:",JSON.stringify(r));
await b.close(); srv.close();
