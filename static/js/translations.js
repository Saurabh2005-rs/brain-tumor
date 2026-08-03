/**
 * Multi-language support for Brain Tumor Detection App
 * English (en) and Hindi (hi)
 */

const translations = {
    en: {
        // Navigation
        appTitle: 'Brain Tumor Detection',
        navHome: 'Home',
        navAnalyze: 'Analyze',
        navHistory: 'History',
        navAPI: 'API',

        // Disclaimer
        disclaimerTitle: 'DISCLAIMER:',
        disclaimerText: 'This is an analysis tool and NOT a medical diagnosis. Always consult qualified medical professionals for official diagnosis and treatment recommendations.',

        // Hero Section
        heroTitle: 'Brain Tumor Detection',
        heroSubtitle: 'Professional evaluation and reporting',
        heroDescription: 'Provide patient details and upload an image for analysis',

        // Upload Section
        uploadTitle: 'Upload Image',
        statusChecking: 'Checking model status...',
        dragDropText: 'Drag & Drop Image Here',
        dragDropSubtext: 'or click to select',
        previewLabel: 'Image Preview',
        actionsLabel: 'Actions',
        analyzeBtn: 'Analyze Image',
        clearBtn: 'Clear',
        analyzingText: 'Analyzing image...',

        patientInfoTitle: 'Patient Details',
        patientNameLabel: 'Patient Name',
        patientNamePlaceholder: 'Enter patient name',
        patientAgeLabel: 'Age',
        patientAgePlaceholder: 'Enter age',

        // Results
        resultsTitle: 'Analysis Results',
        tumorTypeLabel: 'Tumor Type',
        confidenceLabel: 'Confidence Score',
        allPredictionsLabel: 'Class Probabilities',
        downloadReportBtn: 'Download PDF Report',
        viewHeatmapBtn: 'View Grad-CAM Heatmap',
        noTumorDetected: 'No Tumor Detected ✓',
        tumorDetected: 'Tumor Detected!',

        // History
        historyTitle: 'Recent Predictions',
        refreshBtn: 'Refresh',
        clearAllBtn: 'Clear All',
        noPredictions: 'No predictions yet',
        predictionDate: 'Date',
        predictionResult: 'Result',
        predictionConfidence: 'Confidence',

        // API
        apiTitle: 'API Documentation',
        apiPredict: 'Submit an image for tumor detection',
        apiHistory: 'Retrieve recent predictions',
        apiStatus: 'Check API and model status',
        apiDocs: 'Full API documentation in JSON',

        // Footer
        footerDisclaimer: 'For medical diagnosis, always consult with healthcare professionals',

        // Error messages
        errorNoFile: 'No file selected. Please upload an image.',
        errorInvalidFile: 'Invalid file type. Please upload PNG, JPG, or JPEG image.',
        errorUploadFailed: 'Upload failed. Please try again.',
        errorPredictionFailed: 'Prediction failed. Please try again.',
        errorHeatmapFailed: 'Could not generate heatmap.',
        errorReportFailed: 'Could not generate PDF report.',

        // Success messages
        successAnalyzed: 'Analysis completed successfully!',
        successReportDownloaded: 'PDF report downloaded successfully!',
        successCopied: 'Result copied to clipboard!',
        successHistoryCleared: 'History cleared successfully!',
        errorNoResult: 'No result to download.',
        errorHistoryClearFailed: 'Failed to clear history.',
        errorFileSize: 'File size exceeds 16 MB limit.',
    },
    hi: {
        // Navigation
        appTitle: 'ब्रेन ट्यूमर डिटेक्शन',
        navHome: 'होम',
        navAnalyze: 'विश्लेषण',
        navHistory: 'इतिहास',
        navAPI: 'API',

        // Disclaimer
        disclaimerTitle: 'अस्वीकरण:',
        disclaimerText: 'यह एक विश्लेषण उपकरण है और चिकित्सा निदान नहीं है। आधिकारिक निदान और उपचार सिफारिशों के लिए हमेशा योग्य चिकित्सा पेशेवरों से परामर्श लें।',

        // Hero Section
        heroTitle: 'ब्रेन ट्यूमर डिटेक्शन',
        heroSubtitle: 'पेशेवर मूल्यांकन और रिपोर्टिंग',
        heroDescription: 'विश्लेषण के लिए रोगी विवरण प्रदान करें और एक इमेज अपलोड करें',

        // Upload Section
        uploadTitle: 'इमेज अपलोड करें',
        statusChecking: 'मॉडल स्थिति जांच रहे हैं...',
        dragDropText: 'यहाँ ड्रैग और ड्रॉप इमेज',
        dragDropSubtext: 'या चुनने के लिए क्लिक करें',
        previewLabel: 'इमेज प्रीव्यू',
        actionsLabel: 'कार्य',
        analyzeBtn: 'इमेज का विश्लेषण करें',
        clearBtn: 'साफ करें',
        analyzingText: 'इमेज का विश्लेषण जारी है...',

        patientInfoTitle: 'रोगी विवरण',
        patientNameLabel: 'रोगी का नाम',
        patientNamePlaceholder: 'रोगी का नाम दर्ज करें',
        patientAgeLabel: 'आयु',
        patientAgePlaceholder: 'आयु दर्ज करें',

        // Results
        resultsTitle: 'विश्लेषण परिणाम',
        tumorTypeLabel: 'ट्यूमर का प्रकार',
        confidenceLabel: 'आत्मविश्वास स्कोर',
        allPredictionsLabel: 'सभी भविष्यवाणियां',
        downloadReportBtn: 'PDF रिपोर्ट डाउनलोड करें',
        viewHeatmapBtn: 'Grad-CAM हीटमैप देखें',
        noTumorDetected: 'कोई ट्यूमर नहीं मिला ✓',
        tumorDetected: 'ट्यूमर पाया गया!',

        // History
        historyTitle: 'हाल की भविष्यवाणियां',
        refreshBtn: 'रीफ्रेश करें',
        clearAllBtn: 'सब साफ करें',
        noPredictions: 'अभी तक कोई भविष्यवाणी नहीं',
        predictionDate: 'तारीख',
        predictionResult: 'परिणाम',
        predictionConfidence: 'आत्मविश्वास',

        // API
        apiTitle: 'API प्रलेखन',
        apiPredict: 'ट्यूमर डिटेक्शन के लिए इमेज सबमिट करें',
        apiHistory: 'हाल की भविष्यवाणियां प्राप्त करें',
        apiStatus: 'API और मॉडल स्थिति जांचें',
        apiDocs: 'JSON में पूर्ण API प्रलेखन',

        // Footer
        footerDisclaimer: 'चिकित्सा निदान के लिए, हमेशा स्वास्थ्य सेवा प्रदाताओं से परामर्श लें',

        // Error messages
        errorNoFile: 'कोई फ़ाइल चयनित नहीं। कृपया एक इमेज अपलोड करें।',
        errorInvalidFile: 'अमान्य फ़ाइल प्रकार। कृपया PNG, JPG, या JPEG इमेज अपलोड करें।',
        errorUploadFailed: 'अपलोड विफल। कृपया फिर से प्रयास करें।',
        errorPredictionFailed: 'भविष्यवाणी विफल। कृपया फिर से प्रयास करें।',
        errorHeatmapFailed: 'हीटमैप जेनरेट नहीं कर सके।',
        errorReportFailed: 'PDF रिपोर्ट जेनरेट नहीं कर सके।',

        // Success messages
        successAnalyzed: 'विश्लेषण सफलतापूर्वक पूर्ण हुआ!',
        successReportDownloaded: 'PDF रिपोर्ट सफलतापूर्वक डाउनलोड हुई!',
        successCopied: 'परिणाम क्लिपबोर्ड में कॉपी हो गया!',
        successHistoryCleared: 'इतिहास सफलतापूर्वक साफ़ किया गया!',
        errorNoResult: 'डाउनलोड करने के लिए कोई परिणाम नहीं है।',
        errorHistoryClearFailed: 'इतिहास साफ़ करने में विफल।',
        errorFileSize: 'फ़ाइल का आकार 16 एमबी सीमा से अधिक है।',
    }
};

// Current language
let currentLanguage = localStorage.getItem('language') || 'en';

// Initialize language on load
document.addEventListener('DOMContentLoaded', function() {
    initializeLanguage();
    attachLanguageButtons();
});

// Initialize language
function initializeLanguage() {
    setLanguage(currentLanguage);
    updateAllTranslations();
}

// Set language
function setLanguage(lang) {
    if (translations[lang]) {
        currentLanguage = lang;
        localStorage.setItem('language', lang);
        updateAllTranslations();
    }
}

// Update all translations on page
function updateAllTranslations() {
    document.querySelectorAll('[data-i18n]').forEach(element => {
        const key = element.getAttribute('data-i18n');
        if (translations[currentLanguage][key]) {
            element.textContent = translations[currentLanguage][key];
        }
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
        const key = element.getAttribute('data-i18n-placeholder');
        if (translations[currentLanguage][key]) {
            element.placeholder = translations[currentLanguage][key];
        }
    });
}

// Attach language button events
function attachLanguageButtons() {
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const lang = this.getAttribute('data-lang');
            setLanguage(lang);
            
            // Update active state
            document.querySelectorAll('.lang-btn').forEach(b => {
                b.classList.remove('active');
            });
            this.classList.add('active');
        });
    });
    
    // Set initial active button
    document.querySelector(`[data-lang="${currentLanguage}"]`)?.classList.add('active');
}

// Get translated text
function t(key) {
    return translations[currentLanguage][key] || key;
}
