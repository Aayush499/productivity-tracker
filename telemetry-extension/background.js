const LOCAL_SERVER_URL = "http://localhost:8000/api/track";

// Event 1: Listen for when a tab loads a new URL
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  // Only trigger when the page fully loads to avoid spamming redirects
  if (changeInfo.status === 'complete' && tab.url) {
    
    // Ignore internal Chrome settings pages
    if (tab.url.startsWith('chrome://')) return;

    // Verify this tab is the one you are actually looking at
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs.length > 0 && tabs[0].id === tabId) {
        sendTelemetry(tab.url, tab.title);
      }
    });
  }
});

// Event 2: Listen for when you click and switch to an already open tab
chrome.tabs.onActivated.addListener((activeInfo) => {
  chrome.tabs.get(activeInfo.tabId, (tab) => {
    if (tab.url && !tab.url.startsWith('chrome://')) {
      sendTelemetry(tab.url, tab.title);
    }
  });
});

// The function that pushes the data to your local Python daemon
function sendTelemetry(url, title) {
  const payload = {
    url: url,
    window_title: title,
    timestamp: new Date().toISOString(),
    source: "chrome_extension"
  };

  fetch(LOCAL_SERVER_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  }).catch(err => {
    // Fails silently if your Python daemon isn't running
    console.log("Daemon unreachable. Is the Python server running?", err);
  });
}