import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8168);
const b=await chromium.launch({channel:"chrome",headless:true});
for(const [th,sc] of [["light",""],["dark",""],["light","iridescent"]]){
 const p=await (await b.newContext({viewport:{width:390,height:844}})).newPage();
 await p.addInitScript(([sc,th])=>{try{localStorage.setItem("p3dintro","true");localStorage.setItem("p3dtheme",JSON.stringify(th));if(sc)localStorage.setItem("p3dscheme",JSON.stringify(sc))}catch(e){}},[sc,th]);
 await p.goto("http://localhost:8168/index.html"); await p.waitForTimeout(1500);
 const q=p.locator(".receipt:visible .q").first(); await q.scrollIntoViewIfNeeded(); await q.click(); await p.waitForTimeout(700);
 const r=await p.evaluate(()=>{const t=[...document.querySelectorAll(".receipt .tips ul")].find(e=>e.offsetParent);if(!t)return null;const cs=getComputedStyle(t);return {bg:cs.backgroundColor,color:cs.color,h:Math.round(t.getBoundingClientRect().height),text:t.textContent.trim().slice(0,30)}});
 console.log(th,sc||"терракот",JSON.stringify(r));
 await p.screenshot({path:`${OUT}/tip-${th}-${sc||"t"}.png`});
}
await b.close(); srv.close();
