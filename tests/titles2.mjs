import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8165);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1280,height:700}})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
const seen=[]; for(let i=0;i<30;i++){await p.goto("http://localhost:8165/index.html"); await p.waitForTimeout(250); seen.push(await p.textContent("#pageTitle"));}
const u=new Set(seen); let rep=0; for(let i=1;i<seen.length;i++) if(seen[i]===seen[i-1])rep++;
const total=await p.evaluate(()=>0);
console.log((u.size>=15&&rep===0?"OK  ":"FAIL"),"30 загрузок: разных заголовков",u.size,", подряд одинаковых",rep);
await b.close(); srv.close();
