import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8148);
const b=await chromium.launch({channel:"chrome",headless:true});
for(const [w,h,name] of [[1280,900,"d"],[390,844,"m"]]){
 const p=await (await b.newContext({viewport:{width:w,height:h}})).newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
 await p.goto("http://localhost:8148/index.html"); await p.waitForTimeout(1500);
 await p.locator("#calmBtn").scrollIntoViewIfNeeded(); await p.waitForTimeout(400); await p.screenshot({path:`${OUT}/calm-foot-${name}.png`});
 await p.click("#calmBtn"); await p.waitForTimeout(500);
 console.log(name,"режим:",await p.evaluate(()=>document.documentElement.dataset.mode),"кнопка:",await p.textContent("#calmBtn"),errs);
 await p.evaluate(()=>window.scrollTo(0,0)); await p.waitForTimeout(300); await p.screenshot({path:`${OUT}/calm-top-${name}.png`});
 await p.evaluate(()=>window.scrollTo(0,650)); await p.waitForTimeout(300); await p.screenshot({path:`${OUT}/calm-mid-${name}.png`});
 await p.reload(); await p.waitForTimeout(800); console.log(name,"после перезагрузки:",await p.evaluate(()=>document.documentElement.dataset.mode));
}
await b.close(); srv.close();
