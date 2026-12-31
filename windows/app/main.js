// Adventure BD for the computer: one window, the game's own files, and a look for newer ones on the game's server.
const { app, BrowserWindow, protocol, net, ipcMain, shell, session, Menu } = require('electron');
const path = require('path'), fs = require('fs'), crypto = require('crypto'), { pathToFileURL } = require('url');
const SERVER = 'https://adventure-bd-server.kiksquad2.workers.dev', HOME = 'app://game/';
const WWW = path.join(__dirname, 'www');
const STORE = !!process.windowsStore || fs.existsSync(path.join(__dirname, 'store.txt'));   // came from the Microsoft Store: the Store brings the new versions
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
app.commandLine.appendSwitch('force_high_performance_gpu');
app.commandLine.appendSwitch('ignore-gpu-blocklist');
app.commandLine.appendSwitch('disable-features', 'HardwareMediaKeyHandling');
app.commandLine.appendSwitch('js-flags', '--max-old-space-size=6144');
protocol.registerSchemesAsPrivileged([{ scheme: 'app', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, codeCache: true } }]);
if (!app.requestSingleInstanceLock()) app.quit();
let win = null, NEW = null; const DIR = () => path.join(app.getPath('userData'), 'update'), sha = b => crypto.createHash('sha256').update(b).digest('hex');
const okName = p => /^[A-Za-z0-9_][A-Za-z0-9_./-]*$/.test(p) && !p.includes('..');
const MIME = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', json: 'application/json; charset=utf-8', css: 'text/css', jpg: 'image/jpeg', png: 'image/png', webp: 'image/webp', mp4: 'video/mp4', woff2: 'font/woff2' };

// newer files that came earlier, only if they are whole and newer than what was installed
function overlay() {
  try {
    const own = JSON.parse(fs.readFileSync(path.join(WWW, 'pc.json'), 'utf8')), m = JSON.parse(fs.readFileSync(path.join(DIR(), 'pc.json'), 'utf8'));
    if (!(m.n > own.n)) { fs.rmSync(DIR(), { recursive: true, force: true }); return null; }
    const have = {}; for (const f in m.f) if (own.f[f] !== m.f[f].h && (own.f[f] || {}).h !== m.f[f].h) { const p = path.join(DIR(), m.f[f].h); if (!okName(f) || fs.statSync(p).size !== m.f[f].s) return null; have[f] = p; }
    return have;
  } catch { return null; }
}
async function update() {
  try {
    const get = async p => { const r = await net.fetch(SERVER + '/' + p, { cache: 'no-store' }); if (!r.ok) throw Error(p + ' ' + r.status); return Buffer.from(await r.arrayBuffer()); };
    const own = JSON.parse(fs.readFileSync(path.join(WWW, 'pc.json'), 'utf8')); let cur = own.n; try { cur = Math.max(cur, JSON.parse(fs.readFileSync(path.join(DIR(), 'pc.json'), 'utf8')).n); } catch { }
    const raw = await get('pc/pc.json'), m = JSON.parse(raw); if (!(m.n > cur) || m.shell > own.shell) return;
    fs.mkdirSync(DIR(), { recursive: true }); const keep = new Set(['pc.json']);
    for (const f in m.f) {
      const q = m.f[f]; if (!okName(f) || !/^[0-9a-f]{64}$/.test(q.h)) throw Error('name ' + f); if ((own.f[f] || {}).h === q.h) continue; keep.add(q.h); const to = path.join(DIR(), q.h);
      if (fs.existsSync(to) && fs.statSync(to).size === q.s) continue;
      const b = Buffer.concat(await Promise.all(Array.from({ length: q.p || 1 }, (_, i) => get((q.u || f) + (q.p ? '.p' + (i + 1) + '.txt' : ''))))); if (sha(b) !== q.h) throw Error('sum ' + f); fs.writeFileSync(to + '.t', b); fs.renameSync(to + '.t', to);
    }
    fs.writeFileSync(path.join(DIR(), 'pc.t'), raw); fs.renameSync(path.join(DIR(), 'pc.t'), path.join(DIR(), 'pc.json')); for (const f of fs.readdirSync(DIR())) if (!keep.has(f)) fs.rmSync(path.join(DIR(), f), { force: true });
    if (win) win.webContents.send('news', 'ready');
  } catch (e) { console.log('update', String(e)); }
}
function open() {
  win = new BrowserWindow({ width: 1280, height: 720, minWidth: 800, minHeight: 450, fullscreen: !process.argv.includes('--window'), backgroundColor: '#07110e', autoHideMenuBar: true, title: 'Adventure BD', icon: path.join(__dirname, 'icon.png'), show: true, webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, backgroundThrottling: true, spellcheck: false } });
  win.loadURL(HOME + 'index.html'); win.on('closed', () => { win = null; });
  win.webContents.on('before-input-event', (e, k) => { if (k.type !== 'keyDown') return; if (k.key === 'F11' || k.alt && k.key === 'Enter') { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); } else if (k.control && /^[rwRW+=0-]$/.test(k.key) || k.key === 'F5') e.preventDefault(); });
  // the window shows the game and nothing else; links open in the browser of the person
  win.webContents.on('will-navigate', (e, u) => { if (!u.startsWith(HOME)) e.preventDefault(); });
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('render-process-gone', (e, d) => { if (d.reason !== 'clean-exit' && win) setTimeout(() => win && win.reload(), 800); });
  win.webContents.on('console-message', e => { if (process.argv.includes('--log')) console.log(e.message); });
}
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
ipcMain.on('quit', () => app.quit()); ipcMain.on('full', () => win && win.setFullScreen(!win.isFullScreen()));
app.on('window-all-closed', () => app.quit());
app.whenReady().then(() => {
  Menu.setApplicationMenu(null); NEW = STORE ? null : overlay();
  protocol.handle('app', async q => {
    const u = new URL(q.url); let p = decodeURIComponent(u.pathname).slice(1) || 'index.html'; if (u.host !== 'game' || !okName(p)) return new Response('no', { status: 404 });
    const f = NEW && NEW[p] || path.join(WWW, p); if (!fs.existsSync(f)) return new Response('not found', { status: 404 });
    const r = await net.fetch(pathToFileURL(f).toString(), { headers: q.headers }), h = new Headers(r.headers); h.set('content-type', MIME[p.split('.').pop()] || 'application/octet-stream'); h.set('cache-control', 'no-cache'); return new Response(r.body, { status: r.status, headers: h });
  });
  session.defaultSession.setPermissionRequestHandler((w, perm, cb) => cb(['fullscreen', 'pointerLock', 'clipboard-sanitized-write', 'screen-wake-lock'].includes(perm)));
  open(); if (!STORE) setTimeout(update, 15000);
});
