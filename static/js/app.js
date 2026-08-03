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
const modelStatus = document.getElementById('modelStatus');
const historyContainer = document.getElementById('historyContainer');
const refreshHistoryBtn = document.getElementById('refreshHistoryBtn');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');
const patientNameInput = document.getElementById('patientName');
const patientAgeInput = document.getElementById('patientAge');

let selectedFile = null;

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', async () => {
    // Check API status
    await checkApiStatus();
    
    // Setup event listeners
    setupEventListeners();
    
    // Load history
    await loadHistory();
});

// ============================================================================
// API STATUS
// ============================================================================

async function checkApiStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        const statusElement = document.getElementById('modelStatus');
        if (data.model_loaded) {
            statusElement.innerText = 'System Ready';
            statusElement.classList.remove('demo');
            statusElement.classList.add('ready');
        } else {
            statusElement.innerText = 'Demo mode - analysis only';
            statusElement.classList.remove('ready');
            statusElement.classList.add('demo');
        }
    } catch (error) {
        console.error('Error checking API status:', error);
        modelStatus.innerText = 'Connection Error';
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
        showError(t('errorNoFile'));
        return;
    }
    
    // Validate file type
    if (!file.type.startsWith('image/')) {
        showError(t('errorInvalidFile'));
        return;
    }
    
    // Validate file size (16MB)
    if (file.size > 16 * 1024 * 1024) {
        showError(t('errorFileSize'));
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
    if (patientNameInput?.value) {
        formData.append('patient_name', patientNameInput.value.trim());
        window.patientName = patientNameInput.value.trim();
    }
    if (patientAgeInput?.value) {
        formData.append('patient_age', patientAgeInput.value.trim());
        window.patientAge = patientAgeInput.value.trim();
    }
    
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
    const className = result.is_tumor ? 'tumor' : 'no-tumor';
    
    // Handle multi-class predictions
    const tumorType = result.tumor_type || 'Unknown';
    const allPredictions = result.all_predictions || {};
    const patientName = result.patient_name || window.patientName || '';
    const patientAge = result.patient_age || window.patientAge || '';
    const confidence = Math.min(100, Math.max(0, Number(result.confidence) || 0));
    result.confidence = confidence.toFixed(2);
    const patientSummary = patientName || patientAge ? `
                <div class="patient-summary" style="margin-bottom: 20px; padding: 18px; background: rgba(255,255,255,0.85); border-radius: 10px; border: 1px solid rgba(0,0,0,0.08);">
                    ${patientName ? `<div><strong>${t('patientNameLabel')}:</strong> ${patientName}</div>` : ''}
                    ${patientAge ? `<div><strong>${t('patientAgeLabel')}:</strong> ${patientAge}</div>` : ''}
                </div>
            ` : '';
    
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
                    ${result.prediction}
                </div>
                
                ${patientSummary}
                <div style="margin: 20px 0; padding: 15px; background: rgba(0,0,0,0.05); border-radius: 8px;">
                    <div style="font-size: 0.9em; color: #666;">Tumor Type</div>
                    <div style="font-size: 1.5em; font-weight: bold; color: #667eea; margin-top: 5px;">
                        ${tumorType}
                    </div>
                </div>
                
                <div class="confidence-bar">
                    <div class="confidence-label">
                        <span data-i18n="confidenceLabel">Confidence Level</span>
                        <span>${confidence}%</span>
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
                        <span data-i18n="downloadReportBtn">Download Report</span>
                    </button>
                    <button class="btn btn-secondary" onclick="shareResult()">
                        Share Result
                    </button>
                </div>
                
                ${result.demo_mode ? '<p style="margin-top: 15px; font-size: 0.9em; opacity: 0.8;">Demo mode - results are for demonstration only</p>' : ''}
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
        return `
            <div class="history-card ${className} fade-in">
                <div class="history-prediction">${item.prediction}</div>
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
                <div class="history-time">${timeString}</div>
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
        showError(t('errorNoResult'));
        return;
    }

    const payload = {
        result: window.currentResult,
        filepath: window.currentImagePath
    };
    if (window.patientName) payload.patient_name = window.patientName;
    if (window.patientAge) payload.patient_age = window.patientAge;

    const response = await fetch('/api/report', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });

    if (!response.ok) {
        let errorMessage = 'Failed to generate report';
        const contentType = response.headers.get('Content-Type') || '';
        if (contentType.includes('application/json')) {
            const error = await response.json();
            errorMessage = error.error || error.message || errorMessage;
        } else {
            const text = await response.text();
            errorMessage = text || errorMessage;
        }
        showError(errorMessage);
        return;
    }

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Brain_Tumor_Report_${new Date().getTime()}.pdf`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    showNotification(t('successReportDownloaded'));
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
            showNotification(t('successCopied'));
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
    if (patientNameInput) patientNameInput.value = '';
    if (patientAgeInput) patientAgeInput.value = '';
    window.patientName = '';
    window.patientAge = '';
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
            showNotification(t('successHistoryCleared'));
        } else {
            showError(t('errorHistoryClearFailed'));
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
    alertDiv.textContent = message;
    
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
