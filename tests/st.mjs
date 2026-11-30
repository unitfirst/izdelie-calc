import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8142);
const b=await chromium.launch({channel:"chrome",headless:true});
let bad=0;
for(const w of [1440,900,390]){
 const p=await (await b.newContext({viewport:{width:w,height:900}})).newPage();
 await p.goto("http://localhost:8142/index.html"); await p.waitForTimeout(1300);
 for(const tab of ["print","knit","ship"]){ await p.click(`[data-tab="${tab}"]`); await p.waitForTimeout(500);
  const r=await p.evaluate(()=>[...document.querySelectorAll(".inp")].filter(e=>e.offsetParent&&e.querySelector(".st")).map(e=>{const a=e.getBoundingClientRect(),s=e.querySelector(".st").getBoundingClientRect();return Math.round(a.right-s.right)}));
  const off=r.filter(x=>x>2); bad+=off.length; console.log(w,tab,"полей со степпером:",r.length,"не у правого края:",off.length);}
 if(w===1440){await p.click('[data-tab="print"]');await p.waitForTimeout(400);await p.locator("#weight").scrollIntoViewIfNeeded();await p.screenshot({path:OUT+"/st.png"});}
}
console.log(bad?"FAIL":"OK"); await b.close(); srv.close();
