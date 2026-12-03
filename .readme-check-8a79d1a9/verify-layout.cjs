const { chromium }=require('playwright');
const { pathToFileURL }=require('node:url');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 try {
  for (const [width,theme] of [[1000,'dark'],[800,'dark'],[701,'dark'],[700,'light'],[390,'dark'],[320,'light']]) {
   const page=await browser.newPage({viewport:{width,height:900},deviceScaleFactor:1,colorScheme:theme});
   await page.goto(pathToFileURL(path.join(__dirname,'preview-'+theme+'.html')).href);
   await page.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(el=>el.decode())));
   const obs=await page.evaluate(()=>{
     const find=(prefix)=>[...document.images].find(el=>el.alt.startsWith(prefix));
     const rect=(el)=>{const r=el.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};};
     const stats=find('Alireza Ebadi’s GitHub statistics'),streak=find('Alireza Ebadi’s total contributions');
     const snake=find('Animated snake'),maze=find('Pac-Man');
     return {width:document.documentElement.scrollWidth,inner:innerWidth,table:[...document.querySelectorAll('table')].map(t=>[t.clientWidth,t.scrollWidth]),
       stats:rect(stats),streak:rect(streak),snake:rect(snake),maze:rect(maze),mazeSrc:maze.currentSrc.split('/').pop(),
       headings:[...document.querySelectorAll('h2')].map(el=>el.textContent.trim()), techRows:document.querySelectorAll('table tbody tr').length,
       allLoaded:[...document.images].every(img=>img.naturalWidth>0)};
   });
   const sideBySide=Math.abs(obs.stats.y-obs.streak.y)<5;
   console.log(width,theme,JSON.stringify({page:obs.width,table:obs.table,sideBySide,cardWidths:[obs.stats.w,obs.streak.w],cardHeights:[obs.stats.h,obs.streak.h],maze:obs.mazeSrc,loaded:obs.allLoaded}));
   if(obs.width>width||obs.table.some(([w,s])=>s>w+1)||sideBySide!==(width>700)||!obs.allLoaded||obs.techRows!==8||Math.abs(obs.stats.h-obs.streak.h)>6)throw Error('Layout mismatch');
   if(obs.maze.y<obs.snake.y+obs.snake.h||Math.abs(obs.snake.w-obs.maze.w)>2||!obs.mazeSrc.includes(theme))throw Error('Maze layout mismatch');
   if([1000,390,320].includes(width)) {
     await page.waitForTimeout(5400);
     await page.screenshot({path:path.join(__dirname,'dashboard-'+width+'.png'),fullPage:true});
   }
   await page.close();
  }
 } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
