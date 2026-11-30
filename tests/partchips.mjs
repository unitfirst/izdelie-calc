import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8198);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1282,height:1011}})).newPage();const errs=[];p.on("pageerror",e=>errs.push(String(e)));
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8198/index.html");await p.waitForTimeout(2200);
const minOp=[];
await p.evaluate(()=>{window.__m=1;const t=setInterval(()=>{window.__m=Math.min(window.__m,...[...document.querySelectorAll(".pchip,.seg .chip,.tab")].map(e=>+getComputedStyle(e).opacity))},16);window.__t=t;});
for(const k of ["knit","ship","knit","ship","print"]){await p.click(`.pchip[data-p="${k}"]`);await p.waitForTimeout(250);}
console.log("мин. прозрачность чипов и вкладок при переключении:",await p.evaluate(()=>window.__m),"| чипов on:",await p.locator(".pchip.on").count(),"| errs",errs);
await b.close();srv.close();
