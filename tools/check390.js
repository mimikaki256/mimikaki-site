// 使い方：cd _site && python3 -m http.server 8765 & → node tools/check390.js /path/ ...
// 幅390pxで開き、横にはみ出していないか・画像切れがないかを表示する
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});
for(const u of process.argv.slice(2)){
  const r=await p.goto('http://localhost:8765'+u,{waitUntil:'load'}).catch(e=>null);
  const s=await p.evaluate(()=>({w:document.documentElement.scrollWidth,
    small:[...document.querySelectorAll('article *')].filter(el=>el.children.length===0&&el.textContent.trim()&&parseFloat(getComputedStyle(el).fontSize)<15).length,
    broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&!/googlesyndication|googletagmanager/.test(i.src)).length}));
  console.log(r?r.status():'ERR',s.w,'small',s.small,'brokenimg',s.broken,u);
}
await b.close();})();
