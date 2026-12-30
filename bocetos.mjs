import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
import path from 'path';
const b = await chromium.launch({ channel: 'chrome' }), g = await b.newPage();
await g.goto(pathToFileURL(path.resolve('editor/usaservicedogregistration_card_editor.html')).href); await g.waitForTimeout(1500);
await g.addScriptTag({ path: 'b5.js' });
const s = await g.evaluate(() => boceto());
for (let i = 0; i < s.length; i += 4000) console.log('IMG ' + s.slice(i, i + 4000));
await b.close();
