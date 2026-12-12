const {app, BrowserWindow} = require('electron');
const path = require('node:path');

function openWindow() {
  const window = new BrowserWindow({
    webPreferences: {contextIsolation: true, sandbox: true, nodeIntegration: false},
  });
  window.webContents.setWindowOpenHandler(() => ({action: 'deny'}));
  window.webContents.on('will-navigate', event => event.preventDefault());
  return window.loadFile(path.join(__dirname, 'index.html'));
}

app.whenReady().then(openWindow).catch(error => {
  console.error(error.message);
  app.exit(1);
});
app.on('activate', () => {
  if (!BrowserWindow.getAllWindows().length) void openWindow();
});
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
