// Electron Main Process - Sky Gallery
const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { createClient } = require('@supabase/supabase-js');
require('dotenv').config();

// Supabase client
const supabaseUrl = process.env.SUPABASE_URL || 'https://zwmufkoxaraqbmhblair.supabase.co';
const supabaseKey = process.env.SUPABASE_KEY || 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inp3bXVma294YXJhcWJtaGJsYWlyIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc3MDM2NDIyOCwiZXhwIjoyMDg1OTQwMjI4fQ.Jqj2-au290x33B7t991s_GvtiEH52sM0PplDoCY-wuE';
const supabase = createClient(supabaseUrl, supabaseKey);

let mainWindow;

function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1600,
        height: 1000,
        minWidth: 1200,
        minHeight: 800,
        titleBarStyle: 'hiddenInset',
        backgroundColor: '#0f172a',
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            preload: path.join(__dirname, 'preload.js')
        },
        icon: path.join(__dirname, 'assets', 'icon.png')
    });

    mainWindow.loadFile('index.html');
    
    // Dev tools (development only)
    if (process.argv.includes('--dev')) {
        mainWindow.webContents.openDevTools();
    }
}

app.whenReady().then(() => {
    createWindow();

    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) {
            createWindow();
        }
    });
});

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

// IPC Handlers - Supabase operations
ipcMain.handle('login', async (event, { email, password }) => {
    try {
        const { data, error } = await supabase.auth.signInWithPassword({
            email,
            password
        });
        if (error) throw error;
        return { success: true, user: data.user };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('signup', async (event, { email, password, photographerName, fullName }) => {
    try {
        const { data, error } = await supabase.auth.signUp({
            email,
            password
        });
        if (error) throw error;
        
        // Create user profile
        if (data.user) {
            await supabase.from('users').insert({
                id: data.user.id,
                email: data.user.email,
                photographer_name: photographerName,
                full_name: fullName
            });
        }
        
        return { success: true, user: data.user };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('get-gallery', async (event, { limit = 6 }) => {
    try {
        const { data, error } = await supabase
            .from('photos')
            .select('*')
            .eq('status', 'accepted')
            .order('created_at', { ascending: false })
            .limit(limit);
        
        if (error) throw error;
        return { success: true, photos: data || [] };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('upload-photo', async (event, { fileData, filename, metadata }) => {
    try {
        // Upload to storage
        const storagePath = `pending/${filename}`;
        const { error: uploadError } = await supabase.storage
            .from('photos')
            .upload(storagePath, fileData, {
                contentType: 'image/jpeg'
            });
        
        if (uploadError) throw uploadError;
        
        // Get public URL
        const { data: urlData } = supabase.storage
            .from('photos')
            .getPublicUrl(storagePath);
        
        // Create database record
        const { data, error } = await supabase
            .from('photos')
            .insert({
                filename,
                storage_path: storagePath,
                url: urlData.publicUrl,
                status: 'pending',
                airport: metadata.airport,
                aircraft_model: metadata.aircraft_model,
                airline: metadata.airline,
                registration: metadata.registration
            })
            .select()
            .single();
        
        if (error) throw error;
        return { success: true, photo: data };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('get-pending-photos', async () => {
    try {
        const { data, error } = await supabase
            .from('photos')
            .select('*')
            .eq('status', 'pending')
            .order('created_at', { ascending: false });
        
        if (error) throw error;
        return { success: true, photos: data || [] };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('accept-photo', async (event, { photoId, airport }) => {
    try {
        // Get photo
        const { data: photo, error: photoError } = await supabase
            .from('photos')
            .select('*')
            .eq('id', photoId)
            .single();
        
        if (photoError) throw photoError;
        
        // Move file in storage
        const oldPath = photo.storage_path;
        const filename = oldPath.split('/').pop();
        const newPath = `accepted/${airport || 'GENEL'}/${filename}`;
        
        // Download old file
        const { data: fileData, error: downloadError } = await supabase.storage
            .from('photos')
            .download(oldPath);
        
        if (downloadError) throw downloadError;
        
        // Upload to new location
        const { error: uploadError } = await supabase.storage
            .from('photos')
            .upload(newPath, await fileData.arrayBuffer(), {
                contentType: 'image/jpeg',
                upsert: true
            });
        
        if (uploadError) throw uploadError;
        
        // Delete old file
        await supabase.storage.from('photos').remove([oldPath]);
        
        // Get new public URL
        const { data: urlData } = supabase.storage
            .from('photos')
            .getPublicUrl(newPath);
        
        // Update database
        const { data, error } = await supabase
            .from('photos')
            .update({
                status: 'accepted',
                airport: airport || photo.airport || 'GENEL',
                storage_path: newPath,
                url: urlData.publicUrl
            })
            .eq('id', photoId)
            .select()
            .single();
        
        if (error) throw error;
        return { success: true, photo: data };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('reject-photo', async (event, { photoId, reason, message }) => {
    try {
        // Get photo
        const { data: photo, error: photoError } = await supabase
            .from('photos')
            .select('*')
            .eq('id', photoId)
            .single();
        
        if (photoError) throw photoError;
        
        // Move file in storage
        const oldPath = photo.storage_path;
        const filename = oldPath.split('/').pop();
        const newPath = `rejected/${filename}`;
        
        // Download old file
        const { data: fileData, error: downloadError } = await supabase.storage
            .from('photos')
            .download(oldPath);
        
        if (downloadError) throw downloadError;
        
        // Upload to new location
        const { error: uploadError } = await supabase.storage
            .from('photos')
            .upload(newPath, await fileData.arrayBuffer(), {
                contentType: 'image/jpeg',
                upsert: true
            });
        
        if (uploadError) throw uploadError;
        
        // Delete old file
        await supabase.storage.from('photos').remove([oldPath]);
        
        // Get new public URL
        const { data: urlData } = supabase.storage
            .from('photos')
            .getPublicUrl(newPath);
        
        // Update database
        const { data, error } = await supabase
            .from('photos')
            .update({
                status: 'rejected',
                storage_path: newPath,
                url: urlData.publicUrl,
                rejection_reason: reason,
                rejection_message: message || ''
            })
            .eq('id', photoId)
            .select()
            .single();
        
        if (error) throw error;
        return { success: true, photo: data };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('get-airports', async () => {
    try {
        const { data, error } = await supabase
            .from('photos')
            .select('airport')
            .eq('status', 'accepted');
        
        if (error) throw error;
        
        const airports = [...new Set(data.map(p => p.airport).filter(Boolean))].sort();
        return { success: true, airports };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('get-accepted-photos', async (event, { airport }) => {
    try {
        let query = supabase
            .from('photos')
            .select('*')
            .eq('status', 'accepted')
            .order('created_at', { ascending: false });
        
        if (airport) {
            query = query.eq('airport', airport);
        }
        
        const { data, error } = await query;
        
        if (error) throw error;
        return { success: true, photos: data || [] };
    } catch (error) {
        return { success: false, error: error.message };
    }
});
