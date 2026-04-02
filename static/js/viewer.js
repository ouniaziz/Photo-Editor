let currentFilename = '';
let history = [];
let redoStack = [];
let originalImageSrc = '';
let currentImageData = '';
let sliderPosition = 50;
let isDragging = false;
let activeHistogramChannel = 'all';

function initViewer(filename) {
    currentFilename = filename;
    originalImageSrc = `/static/uploads/${filename}`;
    currentImageData = originalImageSrc;
    
    setupAccordions();
    setupSliderDisplays();
    setupOperationButtons();
    setupComparisonSlider();
    setupHistogramChannels();
    loadHistogram();
    updateUndoRedoButtons();
}

function setupAccordions() {
    const headers = document.querySelectorAll('.accordion-header');
    
    headers.forEach((header, index) => {
        const targetId = header.getAttribute('data-target');
        const content = document.getElementById(targetId);
        
        if (index === 0) {
            content.classList.add('show');
            header.classList.add('active');
        }
        
        header.addEventListener('click', () => {
            const isActive = header.classList.contains('active');
            
            headers.forEach(h => {
                h.classList.remove('active');
                const t = document.getElementById(h.getAttribute('data-target'));
                t.classList.remove('show');
            });
            
            if (!isActive) {
                header.classList.add('active');
                content.classList.add('show');
            }
        });
    });
}

function setupSliderDisplays() {
    const sliderConfigs = [
        { slider: 'threshold-value', display: 'threshold-value-display', suffix: '' },
        { slider: 'gaussian-kernel', display: 'gaussian-kernel-display', suffix: '' },
        { slider: 'median-kernel', display: 'median-kernel-display', suffix: '' },
        { slider: 'resize-scale', display: 'resize-scale-display', suffix: '%' },
        { slider: 'rotate-angle', display: 'rotate-angle-display', suffix: '°' },
        { slider: 'canny-low', display: 'canny-low-display', suffix: '' },
        { slider: 'canny-high', display: 'canny-high-display', suffix: '' }
    ];
    
    sliderConfigs.forEach(config => {
        const slider = document.getElementById(config.slider);
        const display = document.getElementById(config.display);
        
        if (slider && display) {
            slider.addEventListener('input', () => {
                display.textContent = slider.value + config.suffix;
            });
        }
    });
}

function setupOperationButtons() {
    document.querySelectorAll('.operation-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const operation = btn.getAttribute('data-operation');
            applyOperation(operation);
        });
    });

    document.querySelectorAll('.rotation-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const angle = parseInt(btn.getAttribute('data-angle'));
            applyOperation('rotate', { angle: angle });
        });
    });

    document.querySelectorAll('.flip-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const direction = btn.getAttribute('data-direction');
            applyOperation('flip', { direction: direction });
        });
    });

    document.querySelectorAll('.edge-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const type = btn.getAttribute('data-type');
            if (type === 'canny') {
                const low = parseInt(document.getElementById('canny-low').value);
                const high = parseInt(document.getElementById('canny-high').value);
                applyOperation('canny', { low_threshold: low, high_threshold: high });
            } else {
                applyOperation(type);
            }
        });
    });

    document.querySelectorAll('.channel-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const channel = btn.getAttribute('data-channel');
            applyOperation('channel', { channel: channel });
        });
    });

    document.getElementById('btn-undo').addEventListener('click', undo);
    document.getElementById('btn-redo').addEventListener('click', redo);
    document.getElementById('btn-reset').addEventListener('click', reset);
    document.getElementById('btn-download').addEventListener('click', downloadImage);
}

function setupComparisonSlider() {
    const handle = document.getElementById('slider-handle');
    const container = document.getElementById('comparison-container');
    const overlay = document.getElementById('processed-overlay');
    
    handle.addEventListener('mousedown', startDrag);
    document.addEventListener('mousemove', drag);
    document.addEventListener('mouseup', stopDrag);
    
    handle.addEventListener('touchstart', startDrag);
    document.addEventListener('touchmove', drag);
    document.addEventListener('touchend', stopDrag);
    
    function startDrag(e) {
        e.preventDefault();
        isDragging = true;
    }
    
    function drag(e) {
        if (!isDragging) return;
        
        const rect = container.getBoundingClientRect();
        const x = (e.clientX || e.touches[0].clientX) - rect.left;
        sliderPosition = Math.max(0, Math.min(100, (x / rect.width) * 100));
        
        handle.style.left = `${sliderPosition}%`;
        overlay.style.clipPath = `inset(0 ${100 - sliderPosition}% 0 0)`;
    }
    
    function stopDrag() {
        isDragging = false;
    }
}

function setupHistogramChannels() {
    document.querySelectorAll('.histogram-channel-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.histogram-channel-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            activeHistogramChannel = btn.getAttribute('data-channel');
            loadHistogram();
        });
    });
}

function getOperationParams(operation) {
    const params = {};
    
    switch (operation) {
        case 'threshold':
            params.type = document.getElementById('threshold-type').value;
            params.value = parseInt(document.getElementById('threshold-value').value);
            params.block_size = 11;
            params.c_value = 2;
            break;
        case 'gaussian_blur':
            params.kernel_size = parseInt(document.getElementById('gaussian-kernel').value);
            break;
        case 'median_blur':
            params.kernel_size = parseInt(document.getElementById('median-kernel').value);
            break;
        case 'resize':
            params.scale = parseInt(document.getElementById('resize-scale').value);
            break;
        case 'rotate':
            params.angle = parseInt(document.getElementById('rotate-angle').value);
            break;
    }
    
    return params;
}

async function applyOperation(operation, customParams = null) {
    const loadingOverlay = document.getElementById('loading-overlay');
    loadingOverlay.classList.remove('hidden');
    
    const params = customParams || getOperationParams(operation);
    
    try {
        const response = await fetch('/api/process', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                filename: currentFilename,
                operation: operation,
                params: params
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            history.push(currentImageData);
            redoStack = [];
            
            currentImageData = data.image;
            updateProcessedImage(data.image);
            
            if (data.histogram) {
                drawHistogram(data.histogram);
            }
            
            updateUndoRedoButtons();
            document.getElementById('processed-label').style.display = 'flex';
        } else {
            showToast(data.error || 'Operation failed', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('An error occurred while processing the image', 'error');
    } finally {
        loadingOverlay.classList.add('hidden');
    }
}

function updateProcessedImage(imageSrc) {
    const processedImg = document.getElementById('processed-image');
    processedImg.src = imageSrc;
}

function undo() {
    if (history.length > 0) {
        redoStack.push(currentImageData);
        currentImageData = history.pop();
        updateProcessedImage(currentImageData);
        updateUndoRedoButtons();
        loadHistogram();
    }
}

function redo() {
    if (redoStack.length > 0) {
        history.push(currentImageData);
        currentImageData = redoStack.pop();
        updateProcessedImage(currentImageData);
        updateUndoRedoButtons();
        loadHistogram();
    }
}

function reset() {
    if (currentImageData !== originalImageSrc) {
        history.push(currentImageData);
    }
    redoStack = [];
    currentImageData = originalImageSrc;
    updateProcessedImage(originalImageSrc);
    document.getElementById('processed-label').style.display = 'none';
    updateUndoRedoButtons();
    loadHistogram();
}

function updateUndoRedoButtons() {
    document.getElementById('btn-undo').disabled = history.length === 0;
    document.getElementById('btn-redo').disabled = redoStack.length === 0;
}

async function downloadImage() {
    if (currentImageData === originalImageSrc) {
        const link = document.createElement('a');
        link.href = originalImageSrc;
        link.download = currentFilename;
        link.click();
        return;
    }
    
    try {
        const response = await fetch('/api/save', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                image: currentImageData,
                original_filename: currentFilename
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            const link = document.createElement('a');
            link.href = data.path;
            link.download = data.filename;
            link.click();
            showToast('Image downloaded successfully!', 'success');
        } else {
            showToast(data.error || 'Failed to download image', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('An error occurred while downloading', 'error');
    }
}

async function loadHistogram() {
    try {
        if (currentImageData.startsWith('data:')) {
            return;
        }
        
        const response = await fetch(`/api/histogram/${currentFilename}`);
        const data = await response.json();
        
        if (data.success) {
            drawHistogram(data.histogram);
        }
    } catch (error) {
        console.error('Error loading histogram:', error);
    }
}

function drawHistogram(histogramData) {
    const canvas = document.getElementById('histogram-canvas');
    const ctx = canvas.getContext('2d');
    
    canvas.width = canvas.offsetWidth * 2;
    canvas.height = canvas.offsetHeight * 2;
    ctx.scale(2, 2);
    
    const width = canvas.offsetWidth;
    const height = canvas.offsetHeight;
    
    ctx.clearRect(0, 0, width, height);
    
    ctx.strokeStyle = '#e5e7eb';
    ctx.lineWidth = 0.5;
    for (let i = 0; i <= 4; i++) {
        const y = (height / 4) * i;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
    }
    
    const colors = {
        red: 'rgba(239, 68, 68, 0.6)',
        green: 'rgba(34, 197, 94, 0.6)',
        blue: 'rgba(59, 130, 246, 0.6)',
        gray: 'rgba(107, 114, 128, 0.6)'
    };
    
    let channelsToShow = [];
    if (activeHistogramChannel === 'all') {
        channelsToShow = Object.keys(histogramData);
    } else if (histogramData[activeHistogramChannel]) {
        channelsToShow = [activeHistogramChannel];
    } else if (histogramData.gray) {
        channelsToShow = ['gray'];
    }
    
    channelsToShow.forEach(channel => {
        const data = histogramData[channel];
        if (!data) return;
        
        const maxVal = Math.max(...data);
        const barWidth = width / 256;
        
        ctx.fillStyle = colors[channel] || colors.gray;
        ctx.beginPath();
        ctx.moveTo(0, height);
        
        for (let i = 0; i < 256; i++) {
            const barHeight = (data[i] / maxVal) * height * 0.9;
            const x = i * barWidth;
            ctx.lineTo(x, height - barHeight);
        }
        
        ctx.lineTo(width, height);
        ctx.closePath();
        ctx.fill();
    });
}

function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast bg-white rounded-lg shadow-lg p-4 flex items-center gap-3 animate-slide-in ${type === 'error' ? 'border-l-4 border-red-500' : 'border-l-4 border-green-500'}`;
    
    const icon = type === 'error' ? 
        '<svg class="w-5 h-5 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>' :
        '<svg class="w-5 h-5 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>';
    
    toast.innerHTML = `
        ${icon}
        <span class="text-gray-700 text-sm">${message}</span>
        <button onclick="this.parentElement.remove()" class="ml-2 text-gray-400 hover:text-gray-600">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
        </button>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease-out forwards';
        setTimeout(() => toast.remove(), 300);
    }, 5000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'fixed bottom-4 right-4 z-50 space-y-2';
    document.body.appendChild(container);
    return container;
}
