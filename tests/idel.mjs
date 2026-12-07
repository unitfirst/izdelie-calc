import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8141);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1100,height:900}})).newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
// с 07.12 список идей в state.sugg (документ настроек); p3dideas — старый формат, переносится один раз
await p.addInitScript(()=>{if(sessionStorage.getItem("x"))return;sessionStorage.setItem("x","1");localStorage.setItem("p3dideas",JSON.stringify([{id:"a1",ts:new Date().toISOString(),text:"тест",sent:true},{id:"a2",ts:new Date().toISOString(),text:"второе",sent:false}]));});
await p.goto("http://localhost:8141/index.html"); await p.waitForTimeout(800);
await p.click('#ideasBtn'); await p.waitForTimeout(500);
console.log("было:",await p.locator(".idea").count());
await p.locator(".idel").first().click(); await p.waitForTimeout(300);
console.log("стало:",await p.locator(".idea").count(),"в памяти:",await p.evaluate(()=>(JSON.parse(localStorage.getItem("p3dcalc")).sugg||[]).filter(i=>!i.del).map(i=>i.id)));
await p.reload(); await p.waitForTimeout(600); await p.click('#ideasBtn'); const n=await p.locator(".idea").count(); console.log("после перезагрузки:",n,errs);
if(n!==1||errs.length){console.log("FAIL");process.exitCode=1;}else console.log("ВСЁ ОК");
await b.close(); srv.close();
