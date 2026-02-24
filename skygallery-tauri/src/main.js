// Sky Gallery - Main JavaScript
import { invoke } from '@tauri-apps/api/core';

// App state
let currentUser = null;
let supabaseService = null;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    console.log('Sky Gallery starting...');
    
    // Setup event listeners
    setupLoginForm();
    setupSignupForm();
    setupNavigation();
    setupUploadForm();
    
    // Check if user is already logged in
    checkExistingSession();
});

// Login form
function setupLoginForm() {
    const loginForm = document.getElementById('login-form');
    const signupForm = document.getElementById('signup-form');
    const showSignup = document.getElementById('show-signup');
    const showLogin = document.getElementById('show-login');
    
    showSignup?.addEventListener('click', (e) => {
        e.preventDefault();
        loginForm.classList.add('hidden');
        signupForm.classList.remove('hidden');
    });
    
    showLogin?.addEventListener('click', (e) => {
        e.preventDefault();
        loginForm.classList.remove('hidden');
        signupForm.classList.add('hidden');
    });
    
    loginForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const remember = document.getElementById('remember').checked;
        
        showStatus('Logging in...', 'info');
        
        try {
            const result = await invoke('login', { email, password });
            currentUser = {
                id: result.id,
                email: result.email,
                name: result.photographer_name || result.full_name || result.email.split('@')[0],
                role: result.role
            };
            showStatus('Login successful!', 'success');
            setTimeout(() => showMainApp(), 500);
        } catch (error) {
            showStatus('Login failed: ' + error, 'error');
        }
    });
}

// Signup form
function setupSignupForm() {
    const signupForm = document.getElementById('signup-form');
    
    signupForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('signup-email').value;
        const password = document.getElementById('signup-password').value;
        const photographerName = document.getElementById('photographer-name').value;
        const fullName = document.getElementById('full-name').value;
        
        showStatus('Creating account...', 'info');
        
        try {
            const result = await invoke('signup', {
                email,
                password,
                photographerName,
                fullName: fullName || null
            });
            currentUser = {
                id: result.id,
                email: result.email,
                name: result.photographer_name || result.full_name || email.split('@')[0],
                role: result.role
            };
            showStatus('Account created successfully!', 'success');
            setTimeout(() => showMainApp(), 500);
        } catch (error) {
            showStatus('Signup failed: ' + error, 'error');
        }
    });
}

// Navigation
function setupNavigation() {
    const navButtons = document.querySelectorAll('.nav-btn');
    const pages = document.querySelectorAll('.page');
    
    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const page = btn.dataset.page;
            
            // Update active button
            navButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Show page
            pages.forEach(p => p.classList.remove('active'));
            const targetPage = document.getElementById(`${page}-page`);
            if (targetPage) {
                targetPage.classList.add('active');
            }
            
            // Load page content
            if (page === 'gallery') {
                loadGallery();
            }
        });
    });
    
    // Logout
    document.getElementById('logout-btn')?.addEventListener('click', () => {
        currentUser = null;
        showLoginScreen();
    });
}

// Upload form
function setupUploadForm() {
    const uploadForm = document.getElementById('upload-form');
    
    uploadForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const fileInput = document.getElementById('photo-file');
        const file = fileInput.files[0];
        
        if (!file) {
            alert('Please select a photo');
            return;
        }
        
        const formData = {
            airport: document.getElementById('airport').value,
            aircraftModel: document.getElementById('aircraft-model').value,
            airline: document.getElementById('airline').value,
            registration: document.getElementById('registration').value,
        };
        
        try {
            // Read file as ArrayBuffer
            const arrayBuffer = await file.arrayBuffer();
            const fileData = Array.from(new Uint8Array(arrayBuffer));
            
            const metadata = {
                airport: formData.airport,
                aircraft_model: formData.aircraftModel,
                airline: formData.airline,
                registration: formData.registration
            };
            
            await invoke('upload_photo', {
                fileData,
                filename: file.name,
                metadata
            });
            
            alert('Photo uploaded successfully!');
            uploadForm.reset();
            
            // Reload gallery
            if (document.getElementById('gallery-page').classList.contains('active')) {
                loadGallery();
            }
        } catch (error) {
            alert('Upload failed: ' + error);
        }
    });
}

// Show login screen
function showLoginScreen() {
    document.getElementById('login-screen').classList.add('active');
    document.getElementById('main-screen').classList.remove('active');
}

// Show main app
function showMainApp() {
    document.getElementById('login-screen').classList.remove('active');
    document.getElementById('main-screen').classList.add('active');
    
    // Update user info
    if (currentUser) {
        document.getElementById('user-name').textContent = currentUser.name || currentUser.email;
        document.getElementById('user-role').textContent = 'User';
    }
    
    // Load gallery
    loadGallery();
}

// Load gallery
async function loadGallery() {
    const galleryGrid = document.getElementById('gallery-grid');
    if (!galleryGrid) return;
    
    galleryGrid.innerHTML = '<div class="loading">Loading gallery...</div>';
    
    try {
        const photos = await invoke('get_gallery', { limit: 6 });
        
        if (photos.length === 0) {
            galleryGrid.innerHTML = '<div class="loading">No photos in gallery yet</div>';
            return;
        }
        
        galleryGrid.innerHTML = photos.map(photo => `
            <div class="gallery-card" onclick="openPhoto('${photo.url}')">
                <img src="${photo.url}" alt="${photo.filename}" loading="lazy">
                <div class="gallery-card-info">
                    <h3>${photo.airport || 'N/A'} - ${photo.registration || 'N/A'}</h3>
                    <p>${photo.aircraft_model || 'Unknown'} - ${photo.airline || 'Unknown'}</p>
                </div>
            </div>
        `).join('');
    } catch (error) {
        galleryGrid.innerHTML = `<div class="loading">Error loading gallery: ${error}</div>`;
    }
}

// Check existing session
function checkExistingSession() {
    // TODO: Check if user is already logged in
    // For now, show login screen
    showLoginScreen();
}

// Show status message
function showStatus(message, type = 'info') {
    const statusEl = document.getElementById('login-status');
    if (!statusEl) return;
    
    statusEl.textContent = message;
    statusEl.className = `status-message ${type}`;
    
    if (type === 'success') {
        setTimeout(() => {
            statusEl.textContent = '';
            statusEl.className = 'status-message';
        }, 3000);
    }
}

// Open photo in full screen
function openPhoto(url) {
    const dialog = document.createElement('div');
    dialog.className = 'photo-dialog';
    dialog.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.9);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
        cursor: pointer;
    `;
    dialog.innerHTML = `<img src="${url}" style="max-width: 90%; max-height: 90%; object-fit: contain;">`;
    dialog.onclick = () => dialog.remove();
    document.body.appendChild(dialog);
}

// Make openPhoto global
window.openPhoto = openPhoto;
