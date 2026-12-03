const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
(async()=>{
  const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
  try {
    for(const width of [900,390]){
      const page=await browser.newPage({viewport:{width,height:600}});
      await page.goto(pathToFileURL(path.resolve(__dirname,'size-test.html')).href);
      console.log(width,await page.locator('img').evaluateAll(imgs=>imgs.map(el=>[el.getBoundingClientRect().width,el.naturalWidth,el.getAttribute('width')])));
      await page.close();
    }
  } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
