import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8134);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:900,height:500},deviceScaleFactor:3})).newPage();
await p.goto("http://localhost:8134/index.html"); await p.waitForTimeout(900);
await p.evaluate(()=>{document.body.innerHTML='<div style="padding:20px;font-size:48px">1 000 ₽ 2025 100 мин</div>';});
await p.screenshot({path:OUT+"/zero.png",clip:{x:0,y:0,width:700,height:120}}); await b.close(); srv.close();
