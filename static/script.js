class FaceDetectionApp {
    constructor() {
        this.currentMode = 'camera';
        this.isStreaming = false;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupDragAndDrop();
    }

    setupEventListeners() {
        // Mode switching
        document.querySelectorAll('.mode-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchMode(e.target.closest('.mode-btn').dataset.mode);
            });
        });

        // Camera controls
        document.getElementById('start-camera').addEventListener('click', () => {
            this.startCamera();
        });

        document.getElementById('stop-camera').addEventListener('click', () => {
            this.stopCamera();
        });

        // Image upload
        document.getElementById('image-input').addEventListener('change', (e) => {
            this.handleImageUpload(e.target.files[0]);
        });

        document.getElementById('upload-area').addEventListener('click', () => {
            document.getElementById('image-input').click();
        });
    }

    setupDragAndDrop() {
        const uploadArea = document.getElementById('upload-area');

        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, this.preventDefaults, false);
        });

        ['dragenter', 'dragover'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => {
                uploadArea.classList.add('drag-over');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => {
                uploadArea.classList.remove('drag-over');
            }, false);
        });

        uploadArea.addEventListener('drop', (e) => {
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.handleImageUpload(files[0]);
            }
        }, false);
    }

    preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    switchMode(mode) {
        if (this.currentMode === mode) return;

        // Stop camera if switching away from camera mode
        if (this.currentMode === 'camera' && this.isStreaming) {
            this.stopCamera();
        }

        this.currentMode = mode;

        // Update UI
        document.querySelectorAll('.mode-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-mode="${mode}"]`).classList.add('active');

        document.querySelectorAll('.mode-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${mode}-mode`).classList.add('active');
    }

    async startCamera() {
        try {
            // Test camera first
            const testResponse = await fetch('/test_camera');
            const testResult = await testResponse.json();
            
            if (testResult.status !== 'success') {
                this.showError('Camera not available: ' + testResult.message);
                return;
            }
            
            const cameraFeed = document.getElementById('camera-feed');
            const placeholder = document.querySelector('.camera-placeholder');
            const startBtn = document.getElementById('start-camera');
            const stopBtn = document.getElementById('stop-camera');

            // Show loading
            placeholder.innerHTML = '<i class="fas fa-spinner fa-spin"></i><p>Starting camera...</p>';
            
            // Start stream
            cameraFeed.src = '/video_feed';
            
            // Wait a moment then show the feed
            setTimeout(() => {
                cameraFeed.style.display = 'block';
                placeholder.style.display = 'none';
                startBtn.style.display = 'none';
                stopBtn.style.display = 'inline-flex';
                this.isStreaming = true;
            }, 1000);

        } catch (error) {
            this.showError('Error starting camera: ' + error.message);
            this.resetCameraUI();
        }
    }

    resetCameraUI() {
        const cameraFeed = document.getElementById('camera-feed');
        const placeholder = document.querySelector('.camera-placeholder');
        const startBtn = document.getElementById('start-camera');
        const stopBtn = document.getElementById('stop-camera');

        cameraFeed.src = '';
        cameraFeed.style.display = 'none';
        placeholder.style.display = 'block';
        placeholder.innerHTML = '<i class="fas fa-camera"></i><p>Click "Start Camera" to begin face detection</p>';
        startBtn.style.display = 'inline-flex';
        stopBtn.style.display = 'none';
        this.isStreaming = false;
    }

    stopCamera() {
        try {
            this.resetCameraUI();
        } catch (error) {
            this.showError('Error stopping camera: ' + error.message);
        }
    }

    async handleImageUpload(file) {
        if (!file) return;

        // Validate file type
        if (!file.type.startsWith('image/')) {
            this.showError('Please select a valid image file.');
            return;
        }

        // Validate file size (max 10MB)
        if (file.size > 10 * 1024 * 1024) {
            this.showError('Image size should be less than 10MB.');
            return;
        }

        try {
            this.showLoading();

            const formData = new FormData();
            formData.append('image', file);

            const response = await fetch('/upload_image', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.success) {
                this.displayImageResult(result);
            } else {
                this.showError(result.error || 'Failed to process image');
            }

        } catch (error) {
            this.showError('Error uploading image: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    displayImageResult(result) {
        const imageResult = document.getElementById('image-result');
        const processedImage = document.getElementById('processed-image');
        const resultInfo = document.getElementById('result-info');

        processedImage.src = result.image;
        
        let infoHTML = `<h3><i class="fas fa-check-circle"></i> Detection Results</h3>`;
        
        if (result.faces && result.faces.length > 0) {
            infoHTML += `<p><strong>Faces detected:</strong> ${result.faces.length}</p>`;
            result.faces.forEach((face, index) => {
                infoHTML += `<p><strong>Face ${index + 1}:</strong> ${face.age}</p>`;
            });
        } else {
            infoHTML += `<p>No faces detected in the image.</p>`;
        }

        resultInfo.innerHTML = infoHTML;
        imageResult.style.display = 'block';

        // Scroll to result
        imageResult.scrollIntoView({ behavior: 'smooth' });
    }

    showLoading() {
        document.getElementById('loading').style.display = 'flex';
    }

    hideLoading() {
        document.getElementById('loading').style.display = 'none';
    }

    showError(message) {
        this.hideLoading();
        
        // Create error notification
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-notification';
        errorDiv.innerHTML = `
            <i class="fas fa-exclamation-triangle"></i>
            <span>${message}</span>
            <button onclick="this.parentElement.remove()">×</button>
        `;
        
        // Add error styles
        errorDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #dc3545;
            color: white;
            padding: 15px 20px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
            z-index: 1001;
            display: flex;
            align-items: center;
            gap: 10px;
            max-width: 400px;
            animation: slideIn 0.3s ease;
        `;

        document.body.appendChild(errorDiv);

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentElement) {
                errorDiv.remove();
            }
        }, 5000);
    }
}

// Add CSS for drag over effect
const style = document.createElement('style');
style.textContent = `
    .upload-area.drag-over {
        border-color: #28a745 !important;
        background: #e8f5e8 !important;
        transform: scale(1.02);
    }
    
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    .error-notification button {
        background: none;
        border: none;
        color: white;
        font-size: 1.2rem;
        cursor: pointer;
        padding: 0;
        margin-left: 10px;
    }
`;
document.head.appendChild(style);

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new FaceDetectionApp();
});