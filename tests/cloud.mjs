import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8201);
const b=await chromium.launch({channel:"chrome",headless:true});
// десктоп
const p=await (await b.newContext({viewport:{width:1282,height:1011},deviceScaleFactor:2})).newPage();const errs=[];p.on("pageerror",e=>errs.push(String(e)));
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8201/index.html");await p.waitForTimeout(1500);await p.addStyleTag({content:".dock{display:none!important}"});
const c=p.locator(".receipt:visible .cloud").first();await c.scrollIntoViewIfNeeded();await p.waitForTimeout(600);
const big=c.locator(".ct").first();{const q=await big.boundingBox();await p.mouse.move(q.x+q.width/2,q.y+q.height/2);}await p.waitForTimeout(300);
console.log("тултип:",await c.locator(".ctip.on").innerText().catch(()=>"нет"));
await c.screenshot({path:OUT+"/cc-a.png"});
const inb=await p.evaluate(()=>[...document.querySelectorAll(".cloud")].filter(c=>c.offsetWidth).map(c=>{const r=c.getBoundingClientRect();return [...c.querySelectorAll(".ct")].every(e=>{const q=e.getBoundingClientRect();return q.left>=r.left&&q.right<=r.right&&q.top>=r.top&&q.bottom<=r.bottom})}));
console.log("все круги внутри рамки:",inb,"errs",errs);
// мобайл: нажатие
const m=await (await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,isMobile:true})).newPage();
await m.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await m.goto("http://localhost:8201/index.html");await m.waitForTimeout(1500);await m.addStyleTag({content:".dock{display:none!important}"});
const mc=m.locator(".receipt:visible .cloud").first();await mc.scrollIntoViewIfNeeded();await m.waitForTimeout(600);
{const q=await mc.locator(".ct").nth(1).boundingBox();await m.touchscreen.tap(q.x+q.width/2,q.y+q.height/2);}await m.waitForTimeout(300);
console.log("моб. тултип после нажатия:",await mc.locator(".ctip.on").innerText().catch(()=>"нет"));
await mc.screenshot({path:OUT+"/cc-m.png"});
await b.close();srv.close();
