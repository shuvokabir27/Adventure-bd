// the few things the game may ask of the machine, nothing more
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('KKPC', { v: 1, quit: () => ipcRenderer.send('quit'), full: () => ipcRenderer.send('full'), news: f => { ipcRenderer.on('news', (e, v) => f(String(v))); } });
