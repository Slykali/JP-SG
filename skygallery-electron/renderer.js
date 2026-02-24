// Sky Gallery - Renderer Process (Frontend)
// Electron version - Cursor gibi profesyonel uygulama!

// App state
let currentUser = null;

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
        
        showStatus('Logging in...', 'info');
        
        try {
            const result = await window.electronAPI.login({ email, password });
            if (result.success) {
                currentUser = {
                    id: result.user.id,
                    email: result.user.email,
                    name: result.user.email.split('@')[0],
                    role: 'user'
                };
                showStatus('Login successful!', 'success');
                setTimeout(() => showMainApp(), 500);
            } else {
                showStatus('Login failed: ' + result.error, 'error');
            }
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
            const result = await window.electronAPI.signup({
                email,
                password,
                photographerName,
                fullName: fullName || null
            });
            if (result.success) {
                currentUser = {
                    id: result.user.id,
                    email: result.user.email,
                    name: photographerName || fullName || email.split('@')[0],
                    role: 'user'
                };
                showStatus('Account created successfully!', 'success');
                setTimeout(() => showMainApp(), 500);
            } else {
                showStatus('Signup failed: ' + result.error, 'error');
            }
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
            } else if (page === 'gallery-window') {
                openGalleryWindow();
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
        
        // Read file as ArrayBuffer
        const arrayBuffer = await file.arrayBuffer();
        const fileData = new Uint8Array(arrayBuffer);
        
        const metadata = {
            airport: document.getElementById('airport').value,
            aircraft_model: document.getElementById('aircraft-model').value,
            airline: document.getElementById('airline').value,
            registration: document.getElementById('registration').value,
        };
        
        try {
            const result = await window.electronAPI.uploadPhoto({
                fileData: Array.from(fileData),
                filename: file.name,
                metadata
            });
            
            if (result.success) {
                alert('Photo uploaded successfully!');
                uploadForm.reset();
                
                // Reload gallery
                if (document.getElementById('gallery-page').classList.contains('active')) {
                    loadGallery();
                }
            } else {
                alert('Upload failed: ' + result.error);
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
        document.getElementById('user-role').textContent = currentUser.role || 'User';
        
        // Show screener button if user is screener
        if (currentUser.role === 'screener' || currentUser.role === 'admin') {
            document.getElementById('screener-btn')?.classList.remove('hidden');
        }
    }
    
    // Update cloud status
    updateCloudStatus();
    
    // Load gallery
    loadGallery();
}

// Update cloud status
async function updateCloudStatus() {
    const statusEl = document.getElementById('cloud-status');
    if (!statusEl) return;
    
    try {
        // Test connection
        await window.electronAPI.getGallery({ limit: 1 });
        statusEl.textContent = '● Cloud Connected';
        statusEl.className = 'status-badge connected';
    } catch (error) {
        statusEl.textContent = '● Cloud Disconnected';
        statusEl.className = 'status-badge disconnected';
    }
}

// Load gallery
async function loadGallery() {
    const galleryGrid = document.getElementById('gallery-grid');
    if (!galleryGrid) return;
    
    galleryGrid.innerHTML = '<div class="loading">Loading gallery...</div>';
    
    try {
        const result = await window.electronAPI.getGallery({ limit: 6 });
        
        if (result.success) {
            const photos = result.photos || [];
            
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
        } else {
            galleryGrid.innerHTML = `<div class="loading">Error loading gallery: ${result.error}</div>`;
        }
    } catch (error) {
        galleryGrid.innerHTML = `<div class="loading">Error loading gallery: ${error}</div>`;
    }
}

// Check existing session
function checkExistingSession() {
    // TODO: Check if user is already logged in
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

// Screener Panel
let currentPendingPhoto = null;

function setupScreenerPanel() {
    const screenerBtn = document.getElementById('screener-btn');
    if (!screenerBtn) return;
    
    screenerBtn.addEventListener('click', () => {
        openScreenerPanel();
    });
    
    // Accept/Reject buttons
    document.getElementById('accept-btn')?.addEventListener('click', async () => {
        if (!currentPendingPhoto) return;
        
        const airport = prompt('Enter airport code (or leave empty):') || null;
        const result = await window.electronAPI.acceptPhoto({
            photoId: currentPendingPhoto.id,
            airport
        });
        
        if (result.success) {
            alert('Photo accepted!');
            loadPendingPhotos();
            currentPendingPhoto = null;
            updateScreenerPreview(null);
        } else {
            alert('Failed to accept: ' + result.error);
        }
    });
    
    document.getElementById('reject-btn')?.addEventListener('click', async () => {
        if (!currentPendingPhoto) return;
        
        const reason = document.getElementById('reject-reason').value;
        const message = document.getElementById('reject-message').value;
        
        if (reason === 'Select rejection reason') {
            alert('Please select a rejection reason');
            return;
        }
        
        const result = await window.electronAPI.rejectPhoto({
            photoId: currentPendingPhoto.id,
            reason,
            message: message || null
        });
        
        if (result.success) {
            alert('Photo rejected!');
            loadPendingPhotos();
            currentPendingPhoto = null;
            updateScreenerPreview(null);
        } else {
            alert('Failed to reject: ' + result.error);
        }
    });
}

function openScreenerPanel() {
    document.getElementById('screener-modal').classList.remove('hidden');
    loadPendingPhotos();
}

function closeScreenerPanel() {
    document.getElementById('screener-modal').classList.add('hidden');
    currentPendingPhoto = null;
}

async function loadPendingPhotos() {
    const list = document.getElementById('pending-list');
    if (!list) return;
    
    list.innerHTML = '<div class="loading">Loading...</div>';
    
    try {
        const result = await window.electronAPI.getPendingPhotos();
        if (result.success) {
            const photos = result.photos || [];
            
            if (photos.length === 0) {
                list.innerHTML = '<div class="loading">No pending photos</div>';
                return;
            }
            
            list.innerHTML = photos.map(photo => `
                <div class="pending-item" onclick="selectPendingPhoto('${photo.id}')">
                    <h4>${photo.airport || 'N/A'} - ${photo.registration || 'N/A'}</h4>
                    <p>${photo.aircraft_model || 'Unknown'} - ${photo.airline || 'Unknown'}</p>
                </div>
            `).join('');
        }
    } catch (error) {
        list.innerHTML = `<div class="loading">Error: ${error}</div>`;
    }
}

async function selectPendingPhoto(photoId) {
    try {
        const result = await window.electronAPI.getPendingPhotos();
        if (result.success) {
            const photo = result.photos.find(p => p.id === photoId);
            if (photo) {
                currentPendingPhoto = photo;
                updateScreenerPreview(photo);
                
                // Highlight selected
                document.querySelectorAll('.pending-item').forEach(item => {
                    item.classList.remove('selected');
                });
                event.target.closest('.pending-item')?.classList.add('selected');
            }
        }
    } catch (error) {
        alert('Error loading photo: ' + error);
    }
}

function updateScreenerPreview(photo) {
    const preview = document.getElementById('screener-preview');
    const info = document.getElementById('screener-info');
    
    if (!photo) {
        preview.innerHTML = '<p>Select a photo to review</p>';
        info.innerHTML = '';
        return;
    }
    
    preview.innerHTML = `<img src="${photo.url}" alt="${photo.filename}">`;
    info.innerHTML = `
        <strong>Airport:</strong> ${photo.airport || 'N/A'}<br>
        <strong>Aircraft:</strong> ${photo.aircraft_model || 'N/A'}<br>
        <strong>Airline:</strong> ${photo.airline || 'N/A'}<br>
        <strong>Registration:</strong> ${photo.registration || 'N/A'}<br>
        <strong>Uploaded:</strong> ${new Date(photo.created_at).toLocaleString()}
    `;
}

// Gallery Window
function setupGalleryWindow() {
    // Will be opened from main app
}

function openGalleryWindow() {
    document.getElementById('gallery-modal').classList.remove('hidden');
    loadGalleryPhotos();
    loadAirports();
}

function closeGalleryWindow() {
    document.getElementById('gallery-modal').classList.add('hidden');
}

async function loadAirports() {
    try {
        const result = await window.electronAPI.getAirports();
        if (result.success) {
            const select = document.getElementById('airport-select');
            select.innerHTML = '<option>All Airports</option>';
            result.airports.forEach(airport => {
                const option = document.createElement('option');
                option.value = airport;
                option.textContent = airport;
                select.appendChild(option);
            });
            
            select.addEventListener('change', () => {
                loadGalleryPhotos(select.value === 'All Airports' ? null : select.value);
            });
        }
    } catch (error) {
        console.error('Error loading airports:', error);
    }
}

async function loadGalleryPhotos(airport = null) {
    const grid = document.getElementById('gallery-photos');
    if (!grid) return;
    
    grid.innerHTML = '<div class="loading">Loading...</div>';
    
    try {
        const result = await window.electronAPI.getAcceptedPhotos({ airport });
        if (result.success) {
            const photos = result.photos || [];
            
            if (photos.length === 0) {
                grid.innerHTML = '<div class="loading">No photos found</div>';
                return;
            }
            
            grid.innerHTML = photos.map(photo => `
                <div class="gallery-photo-item" onclick="openPhoto('${photo.url}')">
                    <img src="${photo.url}" alt="${photo.filename}" loading="lazy">
                    <div class="gallery-photo-info">
                        <h4>${photo.airport || 'N/A'} - ${photo.registration || 'N/A'}</h4>
                        <p>${photo.aircraft_model || 'Unknown'} - ${photo.airline || 'Unknown'}</p>
                    </div>
                </div>
            `).join('');
        }
    } catch (error) {
        grid.innerHTML = `<div class="loading">Error: ${error}</div>`;
    }
}

// Make functions global
window.selectPendingPhoto = selectPendingPhoto;
window.closeScreenerPanel = closeScreenerPanel;
window.closeGalleryWindow = closeGalleryWindow;
window.openGalleryWindow = openGalleryWindow;

// Initialize screener panel on load
document.addEventListener('DOMContentLoaded', () => {
    setupScreenerPanel();
    setupGalleryWindow();
});
