// Get references to all the elements you'll need
const downloadBtn = document.getElementById('downloadBtn');
const videoUrlInput = document.getElementById('videoUrl');
const statusMessage = document.getElementById('statusMessage');
const loader = document.getElementById('loader');
const progressBar = document.getElementById('progressBar');
const progressFill = document.querySelector('.progress');
const progressText = document.getElementById('progressText');
const progressDetails = document.getElementById('progressDetails');
const fileSize = document.getElementById('fileSize');
const downloadSpeed = document.getElementById('downloadSpeed');
const downloadedSize = document.getElementById('downloadedSize');
const eta = document.getElementById('eta');

// Quality control elements
const videoQuality = document.getElementById('videoQuality');
const audioQuality = document.getElementById('audioQuality');
const format = document.getElementById('format');
const musicOnly = document.getElementById('musicOnly');
const cancelBtn = document.getElementById('cancelBtn');

// Debug: Check if elements are found
console.log('Elements found:', {
    downloadBtn: !!downloadBtn,
    videoUrlInput: !!videoUrlInput,
    statusMessage: !!statusMessage,
    loader: !!loader,
    progressBar: !!progressBar,
    progressFill: !!progressFill,
    progressText: !!progressText,
    progressDetails: !!progressDetails,
    fileSize: !!fileSize,
    downloadSpeed: !!downloadSpeed,
    downloadedSize: !!downloadedSize,
    eta: !!eta,
    videoQuality: !!videoQuality,
    audioQuality: !!audioQuality,
    format: !!format,
    musicOnly: !!musicOnly,
    cancelBtn: !!cancelBtn
});

// URL validation function
function isValidUrl(string) {
    try {
        const url = new URL(string);
        return url.protocol === 'http:' || url.protocol === 'https:';
    } catch (_) {
        return false;
    }
}

// Progress update function
function updateProgress(percentage, status = '', details = null) {
    if (progressFill) {
        progressFill.style.width = percentage + '%';
    }
    if (progressText) {
        progressText.textContent = status;
    }
    
    // Update detailed progress if provided
    if (details && progressDetails) {
        progressDetails.style.display = 'block';
        if (fileSize) fileSize.textContent = `Total: ${details.total_size}`;
        if (downloadSpeed) downloadSpeed.textContent = `Speed: ${details.speed}`;
        if (downloadedSize) downloadedSize.textContent = `Downloaded: ${details.downloaded_size}`;
        if (eta) {
            if (details.eta && details.eta !== 'Unknown') {
                eta.textContent = `ETA: ${formatTime(details.eta)}`;
            } else {
                eta.textContent = 'ETA: --';
            }
        }
    }
}

// Format time in seconds to readable format
function formatTime(seconds) {
    if (!seconds || seconds === 'Unknown') return '--';
    
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    
    if (hours > 0) {
        return `${hours}h ${minutes}m`;
    } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
    } else {
        return `${secs}s`;
    }
}

// Fetch real progress from server
async function fetchProgress() {
    try {
        const response = await fetch('http://127.0.0.1:5000/progress');
        const progress = await response.json();
        
        if (progress.status === 'downloading') {
            updateProgress(progress.percent, `Downloading... ${progress.percent}%`, progress);
        } else if (progress.status === 'finished') {
            updateProgress(100, 'Download complete!', progress);
            return true; // Download finished
        } else {
            updateProgress(0, 'Starting download...');
        }
        
        return false; // Still downloading
    } catch (error) {
        console.error('Error fetching progress:', error);
        return false;
    }
}

// Start progress monitoring
function startProgressMonitoring() {
    const interval = setInterval(async () => {
        const finished = await fetchProgress();
        if (finished) {
            clearInterval(interval);
        }
    }, 1000); // Check every second
    
    return interval;
}

// Update download button text based on format selection
function updateDownloadButtonText() {
    const formatValue = format.value;
    const videoQualityValue = videoQuality.value;
    const musicOnlyValue = musicOnly.checked;
    
    let buttonText = '📥 Download Video';
    
    if (musicOnlyValue) {
        buttonText = '🎵 Download Music';
    } else if (formatValue === 'mp3') {
        buttonText = '🎵 Download Audio';
    } else if (formatValue === 'webm') {
        buttonText = '📹 Download WebM';
    } else {
        buttonText = `📹 Download ${videoQualityValue.toUpperCase()}`;
    }
    
    downloadBtn.textContent = buttonText;
}

// Cancel download function
async function cancelDownload() {
    try {
        await fetch('http://127.0.0.1:5000/cancel', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        statusMessage.textContent = 'Download cancelled';
        statusMessage.className = 'error';
        
        // Hide loader and show button
        loader.style.display = 'none';
        progressBar.style.display = 'none';
        cancelBtn.style.display = 'none';
        downloadBtn.style.display = 'block';
        downloadBtn.disabled = false;
        
    } catch (error) {
        console.error('Error cancelling download:', error);
    }
}

// Add event listeners for quality controls
videoQuality.addEventListener('change', updateDownloadButtonText);
audioQuality.addEventListener('change', updateDownloadButtonText);
format.addEventListener('change', updateDownloadButtonText);
musicOnly.addEventListener('change', updateDownloadButtonText);

// Add cancel button event listener
cancelBtn.addEventListener('click', cancelDownload);

// Debug: Test if button click is being detected
downloadBtn.addEventListener('click', () => {
    console.log('Button click detected!');
});

// Add a simple test
console.log('JavaScript loaded successfully!');

downloadBtn.addEventListener('click', async () => {
    console.log('Download button clicked!'); // Debug log
    const videoUrl = videoUrlInput.value.trim();
    console.log('Video URL:', videoUrl); // Debug log

    // --- Start of changes ---

    // 0. Validate input
    if (!videoUrl) {
        console.log('No URL provided'); // Debug log
        statusMessage.textContent = 'Please enter a video URL';
        statusMessage.className = 'error';
        return;
    }

    if (!isValidUrl(videoUrl)) {
        console.log('Invalid URL:', videoUrl); // Debug log
        statusMessage.textContent = 'Please enter a valid URL';
        statusMessage.className = 'error';
        return;
    }

    // 1. Clear previous messages and show the loader
    statusMessage.textContent = '';
    statusMessage.className = '';
    loader.style.display = 'block'; // Show the loading message
    progressBar.style.display = 'block'; // Show progress bar
    progressFill.style.width = '0%'; // Reset progress
    downloadBtn.disabled = true;     // Disable the button
    downloadBtn.style.display = 'none'; // Hide download button
    cancelBtn.style.display = 'block'; // Show cancel button
    
    // Show initial progress
    updateProgress(0, 'Starting download...');
    progressDetails.style.display = 'none'; // Hide details initially
    
    // Start real progress monitoring
    const progressInterval = startProgressMonitoring();

    try {
        // Get quality settings
        const qualitySettings = {
            url: videoUrl,
            videoQuality: videoQuality.value,
            audioQuality: audioQuality.value,
            format: format.value,
            musicOnly: musicOnly.checked
        };
        
        // 2. Send the request to the server (this is the part that waits)
        const response = await fetch('http://127.0.0.1:5000/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(qualitySettings),
        });
        
        // Clear progress monitoring
        clearInterval(progressInterval);

        const result = await response.json();

        if (response.ok) {
            statusMessage.textContent = `Success! Your download is ready.`;
            statusMessage.className = 'success';
            
            // Show download link if filename is provided
            if (result.filename) {
                const downloadLink = document.createElement('a');
                downloadLink.href = `/downloads/${result.filename.split('/').pop()}`;
                downloadLink.textContent = 'Click here to download';
                downloadLink.className = 'download-link';
                downloadLink.download = result.filename.split('/').pop();
                
                // Remove any existing download link
                const existingLink = statusMessage.querySelector('a');
                if (existingLink) existingLink.remove();
                
                statusMessage.appendChild(downloadLink);
            }
        } else {
            statusMessage.textContent = `Error: ${result.error}`;
            statusMessage.className = 'error';
        }
    } catch (error) {
        // Clear progress monitoring on error
        clearInterval(progressInterval);
        statusMessage.textContent = `A network error occurred: ${error.message}`;
        statusMessage.className = 'error';
    } finally {
        // 3. This 'finally' block runs whether the download succeeded or failed
        loader.style.display = 'none';  // Hide the loading message
        progressBar.style.display = 'none'; // Hide progress bar
        downloadBtn.disabled = false;    // Re-enable the button
        downloadBtn.style.display = 'block'; // Show download button
        cancelBtn.style.display = 'none'; // Hide cancel button
    }
    // --- End of changes ---
});