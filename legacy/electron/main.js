// Programme Windows (Electron) : fenêtre unique, aucune ressource extérieure, aucune permission accordée.
const {app, BrowserWindow, Menu, shell, protocol, net, session, screen} = require('electron');
const path = require('path');
const {pathToFileURL} = require('url');

const ROOT = path.join(__dirname, 'app');
protocol.registerSchemesAsPrivileged([{scheme: 'app', privileges: {standard: true, secure: true, supportFetchAPI: true}}]);
if (!app.requestSingleInstanceLock()) app.quit();

let win = null;
function createWindow() {
  Menu.setApplicationMenu(null);
  const wa = screen.getPrimaryDisplay().workAreaSize;
  win = new BrowserWindow({
    width: Math.min(1280, wa.width), height: Math.min(860, wa.height), minWidth: 360, minHeight: 560,
    backgroundColor: '#8FD6FF', title: "EPSIMALA", icon: path.join(__dirname, 'icon.ico'), autoHideMenuBar: true, show: false,
    webPreferences: {contextIsolation: true, nodeIntegration: false, sandbox: true, webSecurity: true, spellcheck: false, devTools: !app.isPackaged},
  });
  if (wa.width <= 1440) win.maximize();          // écrans de portable (1366×768) : plein écran utile
  win.once('ready-to-show', () => win.show());
  win.loadURL('app://local/index.html');
  // Liens externes : uniquement https, ouverts dans le navigateur (et seulement depuis l'espace parents)
  win.webContents.setWindowOpenHandler(({url}) => { if (/^https:\/\//i.test(url)) shell.openExternal(url); return {action: 'deny'} });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('app://local/')) e.preventDefault() });
  win.webContents.on('before-input-event', (e, i) => { if (i.type === 'keyDown' && i.key === 'F11') win.setFullScreen(!win.isFullScreen()) });
}

app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus() } });
app.on('web-contents-created', (e, wc) => wc.on('will-attach-webview', ev => ev.preventDefault()));
app.whenReady().then(() => {
  session.defaultSession.setPermissionRequestHandler((wc, perm, cb) => cb(false));
  session.defaultSession.setPermissionCheckHandler(() => false);
  protocol.handle('app', req => {
    const u = new URL(req.url);
    if (u.host !== 'local') return new Response('', {status: 404});
    const rel = path.normalize(decodeURIComponent(u.pathname)).replace(/^([\\/])+/, '');
    const file = path.join(ROOT, rel);
    if (file !== ROOT && !file.startsWith(ROOT + path.sep)) return new Response('', {status: 403});
    return net.fetch(pathToFileURL(file).toString());
  });
  createWindow();
});
app.on('window-all-closed', () => app.quit());
