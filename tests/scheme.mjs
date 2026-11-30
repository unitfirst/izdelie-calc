import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8152);
const b=await chromium.launch({channel:"chrome",headless:true});
const ctx=await b.newContext({viewport:{width:1280,height:900}}); const p=await ctx.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true");localStorage.setItem("p3dtheme",'"light"')}catch(e){}});
await p.goto("http://localhost:8152/index.html"); await p.waitForTimeout(1500);
await p.evaluate(()=>{document.querySelector(".dock").style.display="none"});
console.log("свотчей:",await p.locator(".schemes .sw").count());
for(const id of ["sunset","rainbow","iridescent"]){
  await p.click(`.schemes .sw[data-sc="${id}"]`); await p.waitForTimeout(300);
  await p.evaluate(()=>window.scrollTo(0,0)); await p.waitForTimeout(200); await p.screenshot({path:`${OUT}/sc-${id}.png`});
}
await p.click('.schemes .sw[data-sc="sage"]');
await p.evaluate(()=>window.scrollTo(0,0)); await p.click('[data-tab="orders"]'); await p.waitForTimeout(400); await p.click(".orow .oname"); await p.waitForTimeout(400); await p.click("#omCard"); await p.waitForTimeout(1500);
const png=await p.evaluate(()=>document.getElementById("cardCanvas").toDataURL("image/png").split(",")[1]); fs.writeFileSync(OUT+"/sc-card.png",Buffer.from(png,"base64"));
await p.reload(); await p.waitForTimeout(800); console.log("после перезагрузки:",await p.evaluate(()=>document.documentElement.dataset.scheme),errs);
await b.close(); srv.close();
