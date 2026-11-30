import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8162);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1280,height:1000}})).newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8162/index.html"); await p.waitForTimeout(1200);
await p.click('[data-tab="orders"]'); await p.waitForTimeout(400); await p.click(".orow .oname"); await p.waitForTimeout(400); await p.click("#omCard"); await p.waitForTimeout(1200);
await p.click('[data-ct="content"]'); await p.waitForTimeout(300); await p.click('[data-mark="photo"]'); await p.waitForTimeout(300);
await p.setInputFiles("#cdPhotoFile",OUT+"/photo-test.jpg"); await p.waitForTimeout(1500);
console.log("кнопка «Убрать фото» видна:",await p.locator("#cdPhotoDel:not([hidden])").count()===1,"фото в хранилище:",await p.evaluate(()=>Object.keys(JSON.parse(localStorage.getItem("p3dphotos")||"{}")).length));
// цвет: клик по кольцу справа-сверху
await p.click('[data-ct="color"]'); await p.waitForTimeout(300); await p.click(".cring-d summary"); await p.waitForTimeout(200); const bb=await p.locator("#crWheel").boundingBox(); await p.mouse.click(bb.x+bb.width*0.9,bb.y+bb.height*0.5); await p.waitForTimeout(1200);
console.log("цвет карточки:",await p.evaluate(()=>cardData.color));
await p.screenshot({path:OUT+"/photo-modal.png"});
const png=await p.evaluate(()=>document.getElementById("cardCanvas").toDataURL("image/png").split(",")[1]); fs.writeFileSync(OUT+"/card-photo.png",Buffer.from(png,"base64"));
console.log(errs); await b.close(); srv.close();
