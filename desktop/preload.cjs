const { contextBridge } = require('electron')

contextBridge.exposeInMainWorld('hortivisionDesktop', {
  platform: process.platform,
  isDesktop: true,
})
