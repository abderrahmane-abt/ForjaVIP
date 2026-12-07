// Background service worker - manages download queue

// --- URL CAPTURE LOGIC ---
let capturedUrls = [];
const MAX_URLS = 50;

chrome.webRequest.onBeforeRequest.addListener(
  (details) => {
    const url = details.url;
    
    if (url.includes('forja.ma') && 
        url.includes('/vod/SNRT/') && 
        url.includes('playlist.m3u8') && 
        url.includes('verify=')) {
      
      const videoIdMatch = url.match(/SNRT\/(\d+)/);
      const videoId = videoIdMatch ? videoIdMatch[1] : 'unknown';
      const timestamp = new Date().toLocaleTimeString();
      
      const entry = {
        url: url,
        videoId: videoId,
        timestamp: timestamp,
        captured: Date.now(),
        id: details.requestId
      };
      
      const isDuplicate = capturedUrls.some(item => item.url === url);
      
      if (!isDuplicate) {
        capturedUrls.unshift(entry);
        if (capturedUrls.length > MAX_URLS) {
          capturedUrls = capturedUrls.slice(0, MAX_URLS);
        }
        
        chrome.storage.local.set({ capturedUrls: capturedUrls }, () => {
          chrome.runtime.sendMessage({ 
            action: 'urlAdded', 
            urls: capturedUrls 
          }).catch(() => {});
        });
        
        chrome.action.setBadgeText({ text: capturedUrls.length.toString() });
        chrome.action.setBadgeBackgroundColor({ color: '#4CAF50' });
      }
    }
  },
  { urls: ["<all_urls>"] }
);

async function loadSavedUrls() {
  const result = await chrome.storage.local.get(['capturedUrls']);
  if (result.capturedUrls) {
    capturedUrls = result.capturedUrls;
    if (capturedUrls.length > 0) {
      chrome.action.setBadgeText({ text: capturedUrls.length.toString() });
      chrome.action.setBadgeBackgroundColor({ color: '#4CAF50' });
    }
  }
}

// --- QUEUE MANAGEMENT LOGIC ---

let downloadQueue = [];
let isDownloading = false;
let activeDownloadWindowId = null;

// Load queue from storage
async function loadQueue() {
  const result = await chrome.storage.local.get(['downloadQueue']);
  downloadQueue = result.downloadQueue || [];
  isDownloading = false;
  activeDownloadWindowId = null;
  console.log('[Queue] Loaded from storage, size:', downloadQueue.length);
  
  // Clean up any orphaned job data from previous session
  await cleanupOrphanedJobs();
  
  // Try to process queue in case it was interrupted
  processQueue();
}

// Clean up job data that might be left over
async function cleanupOrphanedJobs() {
  try {
    const allStorage = await chrome.storage.local.get(null);
    const jobKeys = Object.keys(allStorage).filter(key => key.startsWith('job_'));
    
    // Remove jobs that aren't in the current queue
    for (const key of jobKeys) {
      if (!downloadQueue.includes(key)) {
        await chrome.storage.local.remove(key);
        console.log('[Queue] Cleaned up orphaned job:', key);
      }
    }
  } catch (error) {
    console.error('[Queue] Error cleaning up orphaned jobs:', error);
  }
}

// Save queue to storage
function saveQueue() {
  chrome.storage.local.set({ downloadQueue: downloadQueue }, () => {
    console.log('[Queue] Saved to storage, size:', downloadQueue.length);
  });
}

// Process next item in queue
function processQueue() {
  console.log('[Queue] processQueue called. isDownloading:', isDownloading, 'queueSize:', downloadQueue.length);
  
  if (isDownloading) {
    console.log('[Queue] Already downloading, skipping');
    return;
  }
  
  if (downloadQueue.length === 0) {
    console.log('[Queue] Queue is empty');
    return;
  }

  // Set lock BEFORE creating window
  isDownloading = true;
  
  const jobId = downloadQueue.shift();
  saveQueue();
  
  console.log(`[Queue] Starting download for job: ${jobId}. Remaining in queue: ${downloadQueue.length}`);
  
  // Create downloader window
  chrome.windows.create({
    url: `downloader.html?jobId=${jobId}`,
    type: 'popup',
    width: 500,
    height: 600
  }, (newWindow) => {
    if (chrome.runtime.lastError) {
      console.error('[Queue] Error creating window:', chrome.runtime.lastError);
      isDownloading = false;
      processQueue(); // Try next item
      return;
    }
    
    if (newWindow && newWindow.id) {
      activeDownloadWindowId = newWindow.id;
      console.log('[Queue] Window created with ID:', newWindow.id);
    } else {
      console.error('[Queue] Window created but no ID available');
      isDownloading = false;
      processQueue();
    }
  });
}

// Listen for messages
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log('[Queue] Message received:', request.action);
  
  if (request.action === 'getUrls') {
    sendResponse({ urls: capturedUrls });
  } 
  else if (request.action === 'clearUrls') {
    capturedUrls = [];
    chrome.storage.local.set({ capturedUrls: [] });
    chrome.action.setBadgeText({ text: '' });
    sendResponse({ success: true });
  }
  else if (request.action === 'addToQueue') {
    const jobId = request.jobId;
    
    // Check if job already exists in queue
    if (downloadQueue.includes(jobId)) {
      console.log('[Queue] Job already in queue:', jobId);
      sendResponse({ success: false, message: 'Already in queue' });
      return true;
    }
    
    downloadQueue.push(jobId);
    saveQueue();
    console.log(`[Queue] Job ${jobId} added. Queue size: ${downloadQueue.length}`);
    
    // Try to start immediately if nothing is downloading
    processQueue();
    
    sendResponse({ success: true, message: 'Added to queue' });
  }
  else if (request.action === 'downloadComplete') {
    console.log('[Queue] Download complete notification received');
    
    // Reset state
    isDownloading = false;
    activeDownloadWindowId = null;
    
    // Start next download after brief delay
    setTimeout(() => {
      console.log('[Queue] Processing next item after completion');
      processQueue();
    }, 500);
    
    sendResponse({ success: true });
  }
  else if (request.action === 'getQueueStatus') {
    sendResponse({ 
      queueSize: downloadQueue.length,
      isDownloading: isDownloading 
    });
  }
  
  return true; // Keep channel open for async response
});

// Window close handler
chrome.windows.onRemoved.addListener((windowId) => {
  if (windowId === activeDownloadWindowId) {
    console.log('[Queue] Download window closed manually. WindowId:', windowId);
    
    // Reset state
    isDownloading = false;
    activeDownloadWindowId = null;
    
    // Try next download after brief delay
    setTimeout(() => {
      console.log('[Queue] Processing next item after window close');
      processQueue();
    }, 500);
  }
});

// Initialize on startup/install
chrome.runtime.onStartup.addListener(() => {
  console.log('[Queue] Extension startup');
  loadSavedUrls();
  loadQueue();
});

chrome.runtime.onInstalled.addListener(() => {
  console.log('[Queue] Extension installed/updated');
  loadSavedUrls();
  loadQueue();
});