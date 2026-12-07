// Popup script - handles UI and queue management

const SERVER_URL = 'http://localhost:8765';
let latestUrl = null;
let allUrls = [];

// Check server status
async function checkServerStatus() {
  const statusDot = document.getElementById('serverStatus');
  const statusText = document.getElementById('serverStatusText');
  
  try {
    const response = await fetch(`${SERVER_URL}/status`, { method: 'POST' });
    if (response.ok) {
      statusDot.classList.remove('offline');
      statusText.textContent = 'Server connected ✓';
      return true;
    }
  } catch (error) {
    statusDot.classList.add('offline');
    statusText.textContent = 'Server offline - Run: python3 forja_server.py';
    return false;
  }
  return false;
}

// Display latest URL with download form
function displayLatestUrl(url) {
  const container = document.getElementById('mainContainer');
  latestUrl = url;
  
  const videoIdMatch = url.url.match(/SNRT\/(\d+)/);
  const videoId = videoIdMatch ? videoIdMatch[1] : 'unknown';
  
  container.innerHTML = `
    <div class="latest-url">
      <div class="latest-header">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="20 6 9 17 4 12"></polyline>
        </svg>
        <span>URL Captured!</span>
      </div>
      
      <div class="video-id-display">Video ID: ${videoId}</div>
      
      <form class="download-form" id="downloadForm">
        <div class="form-group">
          <label>📝 Filename (optional)</label>
          <input 
            type="text" 
            id="filenameInput" 
            placeholder="Leave empty for auto-name (forja_${videoId})"
            autocomplete="off"
          />
        </div>
        
        <div class="form-group">
          <label>🎯 Quality</label>
          <select id="qualitySelect">
            <option value="best">Best Quality (Recommended)</option>
            <option value="1080">1080p</option>
            <option value="720">720p</option>
            <option value="480">480p</option>
            <option value="worst">Lowest Quality (Fastest)</option>
          </select>
        </div>
        
        <button type="submit" class="download-btn" id="downloadBtn">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="7 10 12 15 17 10"></polyline>
            <line x1="12" y1="15" x2="12" y2="3"></line>
          </svg>
          Add to Download Queue
        </button>
      </form>
    </div>
    
    <div class="history-section" id="historySection"></div>
  `;
  
  // Setup form submission
  document.getElementById('downloadForm').addEventListener('submit', handleDownload);
  
  // Display history
  displayHistory();
}

// Handle download form submission
async function handleDownload(e) {
  e.preventDefault();
  
  const btn = document.getElementById('downloadBtn');
  const filenameInput = document.getElementById('filenameInput');
  const qualitySelect = document.getElementById('qualitySelect');
  
  // Store original state
  const btnOriginalHTML = btn.innerHTML;
  const isDisabled = btn.disabled;
  
  // Prevent double-submission
  if (isDisabled) return;
  
  btn.disabled = true;
  btn.innerHTML = `
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="12" cy="12" r="10"></circle>
    </svg>
    Adding to queue...
  `;

  const filename = filenameInput.value.trim();
  const quality = qualitySelect.value;
  
  // Check server first
  const serverOnline = await checkServerStatus();
  if (!serverOnline) {
    showNotification('⚠️ Server offline! Run: python3 forja_server.py', 'error');
    btn.disabled = false;
    btn.innerHTML = btnOriginalHTML;
    return;
  }
  
  // Create download request
  const downloadRequest = {
    url: latestUrl.url,
    filename: filename,
    quality: quality,
    videoId: latestUrl.videoId,
    timestamp: new Date().toISOString()
  };

  // Generate unique job ID
  const jobId = `job_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

  console.log('[Popup] Creating job:', jobId);

  // Save request to storage
  chrome.storage.local.set({ [jobId]: downloadRequest }, () => {
    if (chrome.runtime.lastError) {
      console.error('[Popup] Storage error:', chrome.runtime.lastError);
      showNotification('❌ Failed to save job data', 'error');
      btn.disabled = false;
      btn.innerHTML = btnOriginalHTML;
      return;
    }
    
    console.log('[Popup] Job data saved, sending to queue');
    
    // Send to queue
    chrome.runtime.sendMessage({ action: 'addToQueue', jobId: jobId }, (response) => {
      if (chrome.runtime.lastError) {
        console.error('[Popup] Message error:', chrome.runtime.lastError);
        showNotification('❌ Failed to add to queue', 'error');
        btn.disabled = false;
        btn.innerHTML = btnOriginalHTML;
        return;
      }
      
      if (response && response.success) {
        console.log('[Popup] Successfully added to queue');
        showNotification('✅ Added to download queue', 'success');
        
        // Update button briefly
        btn.innerHTML = `
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="20 6 9 17 4 12"></polyline>
          </svg>
          Added!
        `;
        
        setTimeout(() => {
          btn.disabled = false;
          btn.innerHTML = btnOriginalHTML;
        }, 2000);
      } else {
        console.error('[Popup] Queue add failed:', response);
        showNotification('❌ Failed to add to queue', 'error');
        btn.disabled = false;
        btn.innerHTML = btnOriginalHTML;
      }
    });
  });
}

// Display history
function displayHistory() {
  const historySection = document.getElementById('historySection');
  
  if (allUrls.length <= 1) {
    historySection.innerHTML = '';
    return;
  }
  
  const historyUrls = allUrls.slice(1, 6);
  
  const historyHtml = `
    <div class="history-header">
      <h3>📜 Recent Captures</h3>
      <button class="clear-history-btn" id="clearHistoryBtn">Clear All</button>
    </div>
    <div class="history-list">
      ${historyUrls.map(url => {
        const videoIdMatch = url.url.match(/SNRT\/(\d+)/);
        const videoId = videoIdMatch ? videoIdMatch[1] : 'unknown';
        
        return `
          <div class="history-item">
            <div class="history-item-info">
              <div class="history-item-id">Video ID: ${videoId}</div>
              <div class="history-item-time">${url.timestamp}</div>
            </div>
            <button class="use-btn" data-url='${JSON.stringify(url).replace(/'/g, "&apos;")}'>Use</button>
          </div>
        `;
      }).join('')}
    </div>
  `;
  
  historySection.innerHTML = historyHtml;
  
  // Setup event listeners
  const clearBtn = document.getElementById('clearHistoryBtn');
  if (clearBtn) {
    clearBtn.addEventListener('click', clearHistory);
  }
  
  document.querySelectorAll('.use-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const urlData = e.target.getAttribute('data-url');
      try {
        const url = JSON.parse(urlData);
        displayLatestUrl(url);
      } catch (error) {
        console.error('[Popup] Error parsing URL data:', error);
        showNotification('❌ Error loading URL', 'error');
      }
    });
  });
}

// Clear history
function clearHistory() {
  if (!confirm('Clear all captured URLs? This cannot be undone.')) {
    return;
  }
  
  chrome.runtime.sendMessage({ action: 'clearUrls' }, (response) => {
    if (chrome.runtime.lastError) {
      console.error('[Popup] Clear error:', chrome.runtime.lastError);
      showNotification('❌ Failed to clear history', 'error');
      return;
    }
    
    if (response && response.success) {
      allUrls = [];
      latestUrl = null;
      showEmptyState();
      showNotification('✅ History cleared', 'success');
    }
  });
}

// Show empty state
function showEmptyState() {
  const container = document.getElementById('mainContainer');
  container.innerHTML = `
    <div class="empty-state">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="10"></circle>
        <path d="M12 6v6l4 2"></path>
      </svg>
      <h3>No URL captured yet</h3>
      <p>Play a video on forja.ma and it will appear here automatically!</p>
    </div>
  `;
}

// Show notification
function showNotification(message, type = 'success') {
  // Remove existing notifications
  document.querySelectorAll('.notification').forEach(n => n.remove());
  
  const notification = document.createElement('div');
  notification.className = `notification ${type}`;
  notification.textContent = message;
  
  document.body.appendChild(notification);
  
  setTimeout(() => {
    notification.remove();
  }, 4000);
}

// Load URLs
function loadUrls() {
  const container = document.getElementById('mainContainer');
  container.innerHTML = `
    <div class="empty-state">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="10"></circle>
      </svg>
      <p>Loading URLs...</p>
    </div>
  `;
  
  chrome.runtime.sendMessage({ action: 'getUrls' }, (response) => {
    if (chrome.runtime.lastError) {
      console.error('[Popup] Load error:', chrome.runtime.lastError);
      showEmptyState();
      return;
    }
    
    if (response && response.urls && response.urls.length > 0) {
      allUrls = response.urls;
      displayLatestUrl(allUrls[0]);
    } else {
      showEmptyState();
    }
  });
}

// Listen for live updates
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === 'urlAdded') {
    allUrls = message.urls;
    if (allUrls.length > 0) {
      displayLatestUrl(allUrls[0]);
    }
  }
});

// Listen for storage changes
chrome.storage.onChanged.addListener((changes, namespace) => {
  if (namespace === 'local' && changes.capturedUrls) {
    const urls = changes.capturedUrls.newValue || [];
    if (urls.length > 0) {
      allUrls = urls;
      displayLatestUrl(allUrls[0]);
    } else {
      showEmptyState();
    }
  }
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
  console.log('[Popup] Initializing');
  checkServerStatus();
  loadUrls();
  
  // Setup refresh button
  const refreshBtn = document.getElementById('refreshBtn');
  if (refreshBtn) {
    refreshBtn.addEventListener('click', () => {
      console.log('[Popup] Manual refresh triggered');
      loadUrls();
      checkServerStatus();
    });
  }
  
  // Check server status periodically
  setInterval(checkServerStatus, 5000);
});