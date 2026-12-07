// Downloader script - runs in the persistent downloader.html window

const SERVER_URL = 'http://localhost:8765';
const logContent = document.getElementById('logContent');
const statusDot = document.getElementById('serverStatus');
const statusText = document.getElementById('serverStatusText');
let currentJobId = null;
let downloadCompleted = false;

// Check server status
async function checkServerStatus() {
  try {
    const response = await fetch(`${SERVER_URL}/status`, { method: 'POST' });
    if (response.ok) {
      statusDot.classList.add('online');
      statusText.textContent = 'Server connected';
      return true;
    }
  } catch (error) {
    statusDot.classList.remove('online');
    statusText.textContent = 'Server offline - Run python server!';
    return false;
  }
  return false;
}

// Add line to log
function log(message, type = 'info') {
  let prefix = '';
  if (type === 'progress') {
    prefix = '> ';
    if (message.startsWith('[download]')) {
      message = message.substring(10).trim();
    }
  } else if (type === 'info') {
    prefix = 'ℹ️ ';
  } else if (type === 'success') {
    prefix = '\n✅ SUCCESS: ';
  } else if (type === 'error') {
    prefix = '\n❌ ERROR: ';
  }
  
  logContent.textContent += `${prefix}${message}\n`;
  logContent.scrollTop = logContent.scrollHeight;
}

// Start download
async function startDownload(request, jobId) {
  log('Checking server status...');
  const serverOnline = await checkServerStatus();
  
  if (!serverOnline) {
    log('Server is offline! Please run the python server.', 'error');
    log('Command: python3 forja_server.py', 'info');
    notifyDownloadComplete(jobId);
    return;
  }
  
  log(`Starting download for URL: ${request.url.substring(0, 70)}...`);
  log(`Filename: ${request.filename || 'auto-generated'}`);
  log(`Quality: ${request.quality}`);
  log('---');

  try {
    const response = await fetch(`${SERVER_URL}/download`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        url: request.url,
        filename: request.filename,
        quality: request.quality
      })
    });

    if (!response.ok) {
      let errorMsg = `Server error: ${response.status}`;
      try {
        const errorResult = await response.json();
        errorMsg = errorResult.error || errorMsg;
      } catch (e) {
        // Couldn't parse error response
      }
      throw new Error(errorMsg);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) {
        log('---');
        log('Stream finished.');
        break;
      }
      
      buffer += decoder.decode(value, { stream: true });
      
      let boundary = buffer.indexOf('\n');
      while (boundary !== -1) {
        const line = buffer.substring(0, boundary).trim();
        buffer = buffer.substring(boundary + 1);
        
        if (line) {
          try {
            const logEntry = JSON.parse(line);
            
            if (logEntry.type === 'progress') {
              log(logEntry.message, 'progress');
            } else if (logEntry.type === 'info') {
              log(logEntry.message, 'info');
            } else if (logEntry.type === 'success') {
              log(`Downloaded: ${logEntry.file} (${logEntry.size_mb} MB)`, 'success');
              downloadCompleted = true;
              log('Window will close in 5 seconds...');
              setTimeout(() => {
                notifyDownloadComplete(jobId);
                window.close();
              }, 5000);
            } else if (logEntry.type === 'error') {
              log(logEntry.message, 'error');
            }
          } catch (e) {
            console.warn('Could not parse log line:', line);
          }
        }
        boundary = buffer.indexOf('\n');
      }
    }
    
  } catch (error) {
    log(`FATAL ERROR: ${error.message}`, 'error');
    log('Download failed. Check server logs for details.', 'error');
  } finally {
    // Always notify completion, even on error
    if (!downloadCompleted) {
      notifyDownloadComplete(jobId);
    }
  }
}

// Notify background script that download is complete
function notifyDownloadComplete(jobId) {
  console.log('[Downloader] Notifying completion for job:', jobId);
  
  // Clean up job data from storage
  if (jobId) {
    chrome.storage.local.remove(jobId, () => {
      console.log('[Downloader] Job data cleaned up:', jobId);
    });
  }
  
  // Tell background script to process next item
  chrome.runtime.sendMessage({ action: 'downloadComplete' }, (response) => {
    console.log('[Downloader] Completion notification sent, response:', response);
  });
}

// Main initialization
document.addEventListener('DOMContentLoaded', () => {
  logContent.textContent = '';
  
  const urlParams = new URLSearchParams(window.location.search);
  currentJobId = urlParams.get('jobId');

  if (!currentJobId) {
    log('Error: No job ID specified in URL.', 'error');
    notifyDownloadComplete(null);
    return;
  }

  console.log('[Downloader] Starting job:', currentJobId);
  log(`Job ID: ${currentJobId}`, 'info');

  // Retrieve job data from storage
  chrome.storage.local.get(currentJobId, (data) => {
    if (chrome.runtime.lastError) {
      log(`Storage error: ${chrome.runtime.lastError.message}`, 'error');
      notifyDownloadComplete(currentJobId);
      return;
    }

    if (data[currentJobId]) {
      startDownload(data[currentJobId], currentJobId);
    } else {
      log(`Error: Could not find job data for ID: ${currentJobId}`, 'error');
      log('Job may have been cleaned up already.', 'info');
      notifyDownloadComplete(currentJobId);
    }
  });
  
  // Check server status periodically
  setInterval(checkServerStatus, 5000);
});

// Handle window close event
window.addEventListener('beforeunload', () => {
  if (!downloadCompleted) {
    console.log('[Downloader] Window closing before completion');
    notifyDownloadComplete(currentJobId);
  }
});