import { chromium } from 'playwright-core';
import { spawn, execFileSync } from 'child_process';
import fs from 'fs';
const exe = 'sale\\Tarjeta-de-Servicio.exe', dormir = t => new Promise(r => setTimeout(r, t));
async function abrir() {
  const p = spawn(exe, { env: { ...process.env, WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: '--remote-debugging-port=9222' } });
  for (let i = 0; i < 60; i++) { await dormir(1000); try { const b = await chromium.connectOverCDP('http://127.0.0.1:9222'); const g = b.contexts()[0].pages().find(x => x.url().includes('editor-tarjetas')); if (g) { await dormir(2500); return { p, g, b }; } } catch (e) { if (i % 15 === 14) console.log(i, 'salida', p.exitCode, String(e).slice(0, 200)); } }
  console.log(ps("Get-Process Tarjeta*,msedgewebview2 -ErrorAction SilentlyContinue | select Name,Id,MainWindowTitle | ft | Out-String")); throw new Error('no abre');
}
const ok = (n, c) => { console.log((c ? 'OK  ' : 'MAL ') + n); if (!c) process.exitCode = 1; };
const ps = c => execFileSync('powershell', ['-NoProfile', '-Command', c]).toString();
let { p, g, b } = await abrir();
await g.click('[data-card="4"]'); await g.fill('#w_animal', 'LUCY'); await g.fill('#w_task', 'Medical Alert');
await g.click('#keySlot4 .key-link'); await g.fill('#engineKey', process.env.LLAVE); await g.click('#keySave');
await g.waitForFunction(() => document.getElementById('toast4').style.display === 'block'); console.log(await g.innerText('#toast4'));
await g.setInputFiles('#w_photo', 'perro.jpg'); await dormir(1500);
await g.waitForFunction(() => { const e = document.getElementById('w_status'); return e.textContent.startsWith('✓') || e.classList.contains('err'); }, null, { timeout: 900000 });
const st = await g.innerText('#w_status'); ok('motor real: ' + st, st.startsWith('✓ Fondo quitado'));
await dormir(1000); await g.click('#w_save'); await dormir(4000);
ps("$w=New-Object -ComObject WScript.Shell; $null=$w.AppActivate('Save card as'); Start-Sleep 1; $w.SendKeys('{ENTER}')"); await dormir(3000);
const f = ps("Get-ChildItem $env:USERPROFILE -Recurse -Filter 'Carnet de Lucy.png' -ErrorAction SilentlyContinue | select -First 1 -Expand FullName").trim();
ok('Guardar como: ' + f.split('\\').pop(), !!f);
if (f) { const x = fs.readFileSync(f).toString('base64'); for (let i = 0; i < x.length; i += 4000) console.log('IMG ' + x.slice(i, i + 4000)); }
ps("(Get-Process Tarjeta-de-Servicio).CloseMainWindow()"); await dormir(6000); ok('cierra bien', p.exitCode === 0);
({ p, g, b } = await abrir());
ok('reabre en el cuarto con textos y foto', await g.isVisible('#carnet4') && await g.inputValue('#w_animal') === 'LUCY' && await g.inputValue('#w_task') === 'Medical Alert' && await g.isVisible('#w_photoDel'));
for (const n of [1, 2, 3]) { await g.click(`[data-card="${n}"]`); ok('carnet ' + n, await g.isVisible('#carnet' + n)); }
p.kill(); process.exit();
