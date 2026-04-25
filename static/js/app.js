/* ============================================================================
   BRAIN TUMOR DETECTION - FRONTEND LOGIC
   ============================================================================ */

// DOM Elements
const dropZone = document.getElementById('dropZone');
const imageInput = document.getElementById('imageInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const clearBtn = document.getElementById('clearBtn');
const previewContainer = document.getElementById('previewContainer');
const previewImage = document.getElementById('previewImage');
const loadingSpinner = document.getElementById('loadingSpinner');
const resultsContainer = document.getElementById('resultsContainer');
const errorMessage = document.getElementById('errorMessage');
const errorText = document.getElementById('errorText');
const statusBadge = document.getElementById('statusBadge');
const modelStatus = document.getElementById('modelStatus');
const historyContainer = document.getElementById('historyContainer');
const refreshHistoryBtn = document.getElementById('refreshHistoryBtn');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');
const themeToggle = document.getElementById('themeToggle');

let selectedFile = null;

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('🧠 Brain Tumor Detection App Initialized');
    
    // Initialize theme
    initTheme();
    
    // Check API status
    await checkApiStatus();
    
    // Setup event listeners
    setupEventListeners();
    
    // Load history
    await loadHistory();
});

// ============================================================================
// THEME TOGGLE
// ============================================================================

function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-mode');
        updateThemeIcon();
    }
}

themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
    updateThemeIcon();
});

function updateThemeIcon() {
    const icon = themeToggle.querySelector('i');
    if (document.body.classList.contains('dark-mode')) {
        icon.classList.remove('fa-moon');
        icon.classList.add('fa-sun');
    } else {
        icon.classList.remove('fa-sun');
        icon.classList.add('fa-moon');
    }
}

// ============================================================================
// API STATUS
// ============================================================================

async function checkApiStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        const statusElement = document.getElementById('modelStatus');
        if (data.model_loaded) {
            statusElement.innerHTML = '<i class="fas fa-check-circle"></i> Model Ready (Production)';
            statusElement.parentElement.classList.add('ready');
        } else {
            statusElement.innerHTML = '<i class="fas fa-flask"></i> Demo Mode (No Model)';
            statusElement.parentElement.classList.add('demo');
        }
    } catch (error) {
        console.error('Error checking API status:', error);
        modelStatus.innerHTML = '<i class="fas fa-exclamation-circle"></i> Connection Error';
    }
}

// ============================================================================
// EVENT LISTENERS
// ============================================================================

function setupEventListeners() {
    // Drag and drop
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleDrop);
    dropZone.addEventListener('click', () => imageInput.click());
    
    // File input
    imageInput.addEventListener('change', handleFileSelect);
    
    // Buttons
    analyzeBtn.addEventListener('click', handleAnalyze);
    clearBtn.addEventListener('click', handleClear);
    refreshHistoryBtn.addEventListener('click', loadHistory);
    clearHistoryBtn.addEventListener('click', handleClearHistory);
}

// ============================================================================
// DRAG AND DROP
// ============================================================================

function handleDragOver(e) {
    e.preventDefault();
    dropZone.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    dropZone.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        imageInput.files = files;
        handleFileSelect();
    }
}

// ============================================================================
// FILE SELECTION
// ============================================================================

function handleFileSelect() {
    const file = imageInput.files[0];
    
    if (!file) {
        showError('No file selected');
        return;
    }
    
    // Validate file type
    if (!file.type.startsWith('image/')) {
        showError('Please select a valid image file');
        return;
    }
    
    // Validate file size (16MB)
    if (file.size > 16 * 1024 * 1024) {
        showError('File size exceeds 16 MB limit');
        return;
    }
    
    selectedFile = file;
    displayPreview(file);
    hideError();
    clearResults();
}

function displayPreview(file) {
    const reader = new FileReader();
    
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        previewImage.onload = () => {
            previewContainer.style.display = 'grid';
            document.getElementById('fileName').textContent = `📄 ${file.name}`;
            analyzeBtn.disabled = false;
            previewContainer.classList.add('slide-in-up');
        };
    };
    
    reader.readAsDataURL(file);
}

// ============================================================================
// ANALYSIS
// ============================================================================

async function handleAnalyze() {
    if (!selectedFile) {
        showError('Please select an image first');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    
    showLoading(true);
    hideError();
    clearResults();
    
    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        showLoading(false);
        
        if (response.ok && data.success) {
            displayResults(data);
            await loadHistory();  // Refresh history
        } else {
            showError(data.error || 'Prediction failed');
        }
    } catch (error) {
        showLoading(false);
        showError(`Error: ${error.message}`);
        console.error('Prediction error:', error);
    }
}

function displayResults(result) {
    const isTumor = result.is_tumor;
    const className = isTumor ? 'tumor' : 'no-tumor';
    const icon = isTumor ? '⚠️' : '✅';
    
    // Handle multi-class predictions
    const tumorType = result.tumor_type || 'Unknown';
    const allPredictions = result.all_predictions || {};
    
    const predictionsHTML = Object.entries(allPredictions).map(([tumorClass, probability]) => {
        const percentage = typeof probability === 'number' ? probability : (probability * 100).toFixed(2);
        return `
            <div style="padding: 8px; background: rgba(0,0,0,0.05); border-radius: 4px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong>${tumorClass}</strong>
                    <span>${percentage}%</span>
                </div>
                <div style="background: rgba(0,0,0,0.1); height: 6px; border-radius: 3px; margin-top: 4px;">
                    <div style="background: #667eea; height: 100%; border-radius: 3px; width: ${percentage}%;"></div>
                </div>
            </div>
        `;
    }).join('');
    
    const html = `
        <div class="results-container fade-in">
            <div class="result-card ${className}">
                <div class="result-title ${className}">
                    ${icon} ${result.prediction}
                </div>
                
                <div style="margin: 20px 0; padding: 15px; background: rgba(0,0,0,0.05); border-radius: 8px;">
                    <div style="font-size: 0.9em; color: #666;">Tumor Type</div>
                    <div style="font-size: 1.5em; font-weight: bold; color: #667eea; margin-top: 5px;">
                        ${tumorType}
                    </div>
                </div>
                
                <div class="confidence-bar">
                    <div class="confidence-label">
                        <span data-i18n="confidenceLabel">Confidence Level</span>
                        <span>${result.confidence}%</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: 0%;"></div>
                    </div>
                </div>
                
                <div style="margin-top: 20px;">
                    <div style="font-size: 0.95em; font-weight: 600; margin-bottom: 10px;" data-i18n="allPredictionsLabel">Class Probabilities</div>
                    <div style="display: flex; flex-direction: column; gap: 10px;">
                        ${predictionsHTML}
                    </div>
                </div>
                
                <div class="stats-grid" style="margin-top: 20px;">
                    <div class="stat-item">
                        <div class="stat-value">${new Date(result.timestamp).toLocaleTimeString()}</div>
                        <div class="stat-label" data-i18n="predictionDate">Timestamp</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">${result.demo_mode ? 'DEMO' : 'PROD'}</div>
                        <div class="stat-label">Mode</div>
                    </div>
                </div>
                
                <div style="margin-top: 25px; display: flex; gap: 10px; flex-wrap: wrap;">
                    <button class="btn btn-primary" onclick="downloadReport()">
                        <i class="fas fa-download"></i> <span data-i18n="downloadReportBtn">Download Report</span>
                    </button>
                    <button class="btn btn-secondary" onclick="shareResult()">
                        <i class="fas fa-share-alt"></i> Share Result
                    </button>
                </div>
                
                ${result.demo_mode ? '<p style="margin-top: 15px; font-size: 0.9em; opacity: 0.8;">⚠️ Demo mode - results are for demonstration only</p>' : ''}
            </div>
        </div>
    `;
    
    resultsContainer.innerHTML = html;
    resultsContainer.style.display = 'block';
    
    // Animate progress bar
    setTimeout(() => {
        const progressFill = resultsContainer.querySelector('.progress-fill');
        progressFill.style.width = result.confidence + '%';
    }, 100);
    
    // Store current result for report generation
    window.currentResult = result;
    window.currentImagePath = result.filepath;
    
    // Scroll to results
    resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ============================================================================
// HISTORY
// ============================================================================

async function loadHistory() {
    try {
        const response = await fetch('/api/history?limit=5');
        const data = await response.json();
        
        if (data.success && data.history.length > 0) {
            displayHistory(data.history);
        } else {
            historyContainer.innerHTML = '<p class="no-data">No predictions yet</p>';
        }
    } catch (error) {
        console.error('Error loading history:', error);
        historyContainer.innerHTML = '<p class="no-data">Failed to load history</p>';
    }
}

function displayHistory(history) {
    const html = history.map(item => {
        const date = new Date(item.timestamp);
        const timeString = date.toLocaleString();
        const className = item.is_tumor ? 'tumor' : 'no-tumor';
        const icon = item.is_tumor ? '⚠️' : '✅';
        
        return `
            <div class="history-card ${className} fade-in">
                <div class="history-prediction">${icon} ${item.prediction}</div>
                <div class="history-confidence">
                    Confidence: <strong>${item.confidence}%</strong>
                </div>
                <div class="stats-grid" style="gap: 10px; margin-top: 12px;">
                    <div class="stat-item" style="background: rgba(0,0,0,0.05); padding: 8px;">
                        <div class="stat-value" style="font-size: 1em;">${item.probability_tumor}%</div>
                        <div class="stat-label" style="font-size: 0.75em;">Tumor</div>
                    </div>
                    <div class="stat-item" style="background: rgba(0,0,0,0.05); padding: 8px;">
                        <div class="stat-value" style="font-size: 1em;">${item.probability_no_tumor}%</div>
                        <div class="stat-label" style="font-size: 0.75em;">No Tumor</div>
                    </div>
                </div>
                <div class="history-time">🕐 ${timeString}</div>
            </div>
        `;
    }).join('');
    
    historyContainer.innerHTML = html;
}

// ============================================================================
// REPORT GENERATION
// ============================================================================

async function downloadReport() {
    if (!window.currentResult) {
        showError('No result to download');
        return;
    }
    
    try {
        showLoading(true);
        
        const response = await fetch('/api/report', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                result: window.currentResult,
                filepath: window.currentImagePath
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            showError(error.error || 'Failed to generate report');
            showLoading(false);
            return;
        }
        
        // Download PDF
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Brain_Tumor_Report_${new Date().getTime()}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        showLoading(false);
        showNotification('Report downloaded successfully!');
    } catch (error) {
        showLoading(false);
        showError(`Error: ${error.message}`);
        console.error('Report download error:', error);
    }
}

function shareResult() {
    if (!window.currentResult) return;
    
    const text = `Brain Tumor Detection Result:\n${window.currentResult.prediction}\nConfidence: ${window.currentResult.confidence}%`;
    
    if (navigator.share) {
        navigator.share({
            title: 'Brain Tumor Detection Result',
            text: text
        });
    } else {
        // Fallback: Copy to clipboard
        navigator.clipboard.writeText(text).then(() => {
            showNotification('Result copied to clipboard!');
        });
    }
}

// ============================================================================
// CLEAR FUNCTIONS
// ============================================================================

function handleClear() {
    selectedFile = null;
    imageInput.value = '';
    previewContainer.style.display = 'none';
    clearResults();
    analyzeBtn.disabled = true;
}

function clearResults() {
    resultsContainer.style.display = 'none';
    resultsContainer.innerHTML = '';
    window.currentResult = null;
}

async function handleClearHistory() {
    if (!confirm('Are you sure you want to clear all prediction history?')) {
        return;
    }
    
    try {
        const response = await fetch('/api/clear-history', {
            method: 'DELETE'
        });
        
        if (response.ok) {
            historyContainer.innerHTML = '<p class="no-data">No predictions yet</p>';
            showNotification('History cleared successfully!');
        } else {
            showError('Failed to clear history');
        }
    } catch (error) {
        showError(`Error: ${error.message}`);
    }
}

// ============================================================================
// UI HELPERS
// ============================================================================

function showLoading(show) {
    if (show) {
        loadingSpinner.style.display = 'flex';
        analyzeBtn.disabled = true;
    } else {
        loadingSpinner.style.display = 'none';
        analyzeBtn.disabled = !selectedFile;
    }
}

function showError(message) {
    errorText.textContent = message;
    errorMessage.style.display = 'flex';
    errorMessage.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideError() {
    errorMessage.style.display = 'none';
}

function showNotification(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-success fade-in';
    alertDiv.innerHTML = `<i class="fas fa-check-circle"></i> ${message}`;
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}

// ============================================================================
// KEYBOARD SHORTCUTS
// ============================================================================

document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + Enter to analyze
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        if (!analyzeBtn.disabled) {
            handleAnalyze();
        }
    }
});

// ============================================================================
// DEBUG
// ============================================================================

console.log('%c🧠 Brain Tumor Detection App v2.0', 'color: #667eea; font-size: 16px; font-weight: bold;');
console.log('%cReady for predictions', 'color: #10b981; font-size: 12px;');
