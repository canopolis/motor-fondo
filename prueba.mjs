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
await g.click('[data-card="3"]'); await g.click('#v_useAddress'); await g.fill('#v_chip', '123456789012345');
await dormir(1000); await g.click('#v_save'); await dormir(4000);
ps("$w=New-Object -ComObject WScript.Shell; $null=$w.AppActivate('Save card as'); Start-Sleep 1; $w.SendKeys('{ENTER}')"); await dormir(3000);
const f = ps("Get-ChildItem $env:USERPROFILE -Recurse -Filter 'Carnet de Tucker.png' -ErrorAction SilentlyContinue | select -First 1 -Expand FullName").trim();
ok('Guardar como: ' + f.split('\\').pop(), !!f);
if (f) { const x = fs.readFileSync(f).toString('base64'); for (let i = 0; i < x.length; i += 4000) console.log('IMG ' + x.slice(i, i + 4000)); }
ps("(Get-Process Tarjeta-de-Servicio).CloseMainWindow()"); await dormir(6000); ok('cierra bien', p.exitCode === 0);
({ p, g, b } = await abrir());
ok('reabre en el tercero con microchip', await g.isVisible('#carnet3') && await g.isVisible('#v_chip') && await g.inputValue('#v_chip') === '123456789012345');
await g.click('#v_useAddress'); ok('vuelve a direccion', await g.isVisible('#v_hide') && await g.isHidden('#v_chip'));
p.kill(); process.exit();
