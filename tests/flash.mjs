import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8153);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1280,height:900}})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8153/index.html"); await p.waitForTimeout(2500);
await p.evaluate(()=>{document.querySelector(".dock").style.display="none"});
let bad=0;
for(const [sel,name] of [["#themeBtn","тема"],["#calmBtn","режим"],["#calmBtn","режим назад"],['.schemes .sw[data-sc="sky"]',"цвет"],["#themeBtn","тема 2"]]){
  await p.evaluate(()=>{window.__min=1;window.__t=performance.now();const f=()=>{document.querySelectorAll(".panel,.tabs,.receipt,.combo,header").forEach(e=>{if(e.offsetParent){const o=+getComputedStyle(e).opacity;if(o<window.__min)window.__min=o}});if(performance.now()-window.__t<1500)requestAnimationFrame(f)};f()});
  await p.click(sel); await p.waitForTimeout(1700);
  const m=await p.evaluate(()=>window.__min); if(m<0.99)bad++; console.log(name,"минимальная непрозрачность блоков после клика:",m);
}
console.log(bad?"FAIL":"OK"); await b.close(); srv.close();
