import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8169);
const b=await chromium.launch({channel:"chrome",headless:true});
for(const sc of ["sage","rainbow","sunset"]){
 const p=await (await b.newContext({viewport:{width:900,height:600},deviceScaleFactor:2})).newPage();
 await p.addInitScript(sc=>{try{localStorage.setItem("p3dintro","true");localStorage.setItem("p3dscheme",JSON.stringify(sc));localStorage.setItem("p3dtheme",'"light"')}catch(e){}},sc);
 await p.goto("http://localhost:8169/index.html"); await p.waitForTimeout(1500);
 await p.click("#weight"); await p.waitForTimeout(400);
 const bb=await p.locator("#weight").locator("xpath=ancestor::div[contains(@class,'inp')]").boundingBox();
 await p.screenshot({path:`${OUT}/ul-${sc}.png`,clip:{x:bb.x-10,y:bb.y-10,width:bb.width+20,height:bb.height+20}});
}
await b.close(); srv.close();
