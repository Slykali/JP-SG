// Preload script - Bridge between main and renderer
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
    // Auth
    login: (credentials) => ipcRenderer.invoke('login', credentials),
    signup: (data) => ipcRenderer.invoke('signup', data),
    
    // Photos
    getGallery: (options) => ipcRenderer.invoke('get-gallery', options),
    uploadPhoto: (data) => ipcRenderer.invoke('upload-photo', data),
    getPendingPhotos: () => ipcRenderer.invoke('get-pending-photos'),
    acceptPhoto: (data) => ipcRenderer.invoke('accept-photo', data),
    rejectPhoto: (data) => ipcRenderer.invoke('reject-photo', data),
    getAirports: () => ipcRenderer.invoke('get-airports'),
    getAcceptedPhotos: (options) => ipcRenderer.invoke('get-accepted-photos', options),
});
