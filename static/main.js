// Translation data
const translations = {
  tk: {
    settings: 'Sazlamalar',
    urlLabel: 'Web sahypa URL',
    urlPlaceholder: 'https://example.com',
    selectorLabel: 'CSS Selector (opsiýonal)',
    selectorPlaceholder: '.article p, .content, h2',
    selectorHint: 'Boş goysaňyz, ähli esasy tekstler alynýar',
    maxItemsLabel: 'Maksimum elementler',
    waitTimeLabel: 'Garaşma wagty (s)',
    advancedSettings: 'Giňişleýin sazlamalar',
    jsRender: 'JavaScript render',
    extractMeta: 'Metadata al',
    extractImages: 'Suratlary al',
    extractLinks: 'Linkleri al',
    extractVideos: 'Video al',
    extractAudio: 'Audio al',
    startButton: 'Başla',
    loading: 'Ýüklenýär...',
    results: 'Netijeleri',
    elements: 'element',
    exportJson: 'JSON göçür',
    exportCsv: 'CSV göçür',
    copy: 'Göçür',
    pageInfo: 'Sahypa maglumatlary',
    title: 'Başlyk',
    description: 'Düşündiriş',
    keywords: 'Açar sözler',
    author: 'Awtor',
    images: 'Suratlar',
    links: 'Linkler',
    videos: 'Videolar',
    audio: 'Audio faýllar',
    textElements: 'Tekst elementleri',
    error: 'Ýalňyşlyk ýüze çykdy!',
    history: 'Geçmiş',
    clearCache: 'Cache-i arassala',
    about: 'Biz barada',
    noHistory: 'Heniz geçmiş ýok',
    cacheCleared: 'Cache üstünlikli arassalandy!',
    dataCopied: 'Maglumatlar göçürildi!',
    exportSuccess: 'faýly üstünlikli göçürildi!',
    confirmClearCache: 'Cache arassalansynmy?',
    internal: 'içerki',
    external: 'daşarky',
    videoEmbed: 'Embed video',
    videoFile: 'Video faýl',
    playVideo: 'Oýnat',
    downloadAudio: 'Göçür'
  },
  en: {
    settings: 'Settings',
    urlLabel: 'Web Page URL',
    urlPlaceholder: 'https://example.com',
    selectorLabel: 'CSS Selector (optional)',
    selectorPlaceholder: '.article p, .content, h2',
    selectorHint: 'If left empty, all main texts will be extracted',
    maxItemsLabel: 'Maximum Elements',
    waitTimeLabel: 'Wait Time (s)',
    advancedSettings: 'Advanced Settings',
    jsRender: 'JavaScript render',
    extractMeta: 'Extract Metadata',
    extractImages: 'Extract Images',
    extractLinks: 'Extract Links',
    extractVideos: 'Extract Videos',
    extractAudio: 'Extract Audio',
    startButton: 'Start',
    loading: 'Loading...',
    results: 'Results',
    elements: 'elements',
    exportJson: 'Export JSON',
    exportCsv: 'Export CSV',
    copy: 'Copy',
    pageInfo: 'Page Information',
    title: 'Title',
    description: 'Description',
    keywords: 'Keywords',
    author: 'Author',
    images: 'Images',
    links: 'Links',
    videos: 'Videos',
    audio: 'Audio Files',
    textElements: 'Text Elements',
    error: 'An error occurred!',
    history: 'History',
    clearCache: 'Clear Cache',
    about: 'About Us',
    noHistory: 'No history yet',
    cacheCleared: 'Cache cleared successfully!',
    dataCopied: 'Data copied!',
    exportSuccess: 'file exported successfully!',
    confirmClearCache: 'Clear cache?',
    internal: 'internal',
    external: 'external',
    videoEmbed: 'Embedded video',
    videoFile: 'Video file',
    playVideo: 'Play',
    downloadAudio: 'Download'
  }
};

// Global state
let currentData = null;
let scrapingHistory = [];
let currentLang = localStorage.getItem('language') || 'tk';
let currentTheme = localStorage.getItem('theme') || 'light';

// DOM Elements
const form = document.getElementById('scrapeForm');
const result = document.getElementById('result');
const loadingIndicator = document.getElementById('loadingIndicator');
const historyBtn = document.getElementById('historyBtn');
const clearCacheBtn = document.getElementById('clearCacheBtn');
const historyModal = document.getElementById('historyModal');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
  loadHistory();
  setupEventListeners();
  initializeTheme();
  initializeLanguage();
});

// Event Listeners
function setupEventListeners() {
  form.addEventListener('submit', handleSubmit);
  historyBtn.addEventListener('click', openHistory);
  clearCacheBtn.addEventListener('click', clearCache);
  
  // Theme toggle
  const themeToggle = document.getElementById('themeToggle');
  if (themeToggle) {
    themeToggle.addEventListener('click', toggleTheme);
  }
  
  // Language switcher
  const langBtns = document.querySelectorAll('.lang-btn');
  langBtns.forEach(btn => {
    btn.addEventListener('click', () => switchLanguage(btn.dataset.lang));
  });
  
  // Close modal on outside click
  historyModal.addEventListener('click', (e) => {
    if (e.target === historyModal) closeHistory();
  });
}

// Toggle Advanced Options
function toggleAdvanced() {
  const options = document.getElementById('advancedOptions');
  const parent = options.parentElement;
  
  if (options.classList.contains('active')) {
    options.classList.remove('active');
    parent.classList.remove('active');
  } else {
    options.classList.add('active');
    parent.classList.add('active');
  }
}

// Theme Management
function initializeTheme() {
  if (currentTheme === 'dark') {
    document.body.classList.add('dark-theme');
    updateThemeIcon();
  }
}

function toggleTheme() {
  document.body.classList.toggle('dark-theme');
  currentTheme = document.body.classList.contains('dark-theme') ? 'dark' : 'light';
  localStorage.setItem('theme', currentTheme);
  updateThemeIcon();
}

function updateThemeIcon() {
  const themeToggle = document.getElementById('themeToggle');
  if (!themeToggle) return;
  const icon = themeToggle.querySelector('i');
  
  if (currentTheme === 'dark') {
    icon.className = 'fas fa-sun';
  } else {
    icon.className = 'fas fa-moon';
  }
}

// Language Management
function initializeLanguage() {
  updateLanguage();
  updateLanguageButtons();
}

function switchLanguage(lang) {
  currentLang = lang;
  localStorage.setItem('language', lang);
  updateLanguage();
  updateLanguageButtons();
}

function updateLanguageButtons() {
  document.querySelectorAll('.lang-btn').forEach(btn => {
    if (btn.dataset.lang === currentLang) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  });
}

function updateLanguage() {
  const trans = translations[currentLang];
  
  // Update all elements with data-i18n attribute
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (trans[key]) {
      el.textContent = trans[key];
    }
  });
  
  // Update placeholders
  document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
    const key = el.getAttribute('data-i18n-placeholder');
    if (trans[key]) {
      el.placeholder = trans[key];
    }
  });
  
  // Update titles
  document.querySelectorAll('[data-i18n-title]').forEach(el => {
    const key = el.getAttribute('data-i18n-title');
    if (trans[key]) {
      el.title = trans[key];
    }
  });
}

function t(key) {
  return translations[currentLang][key] || key;
}

// Handle Form Submit
async function handleSubmit(e) {
  e.preventDefault();
  
  const url = document.getElementById('url').value.trim();
  const selector = document.getElementById('selector').value.trim();
  const max_items = document.getElementById('max_items').value;
  const js_render = document.getElementById('js_render').checked;
  const extract_meta = document.getElementById('extract_meta').checked;
  const extract_images = document.getElementById('extract_images').checked;
  const extract_links = document.getElementById('extract_links').checked;
  const extract_videos = document.getElementById('extract_videos').checked;
  const extract_audio = document.getElementById('extract_audio').checked;

  // Show loading
  result.innerHTML = '';
  loadingIndicator.style.display = 'block';
  const loadingText = loadingIndicator.querySelector('p');
  if (loadingText) loadingText.textContent = t('loading');

  try {
    const res = await fetch('/api/scrape', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        url, 
        selector, 
        max_items, 
        js_render,
        extract_meta,
        extract_images,
        extract_links,
        extract_videos,
        extract_audio
      })
    });
    
    const data = await res.json();
    
    // Hide loading
    loadingIndicator.style.display = 'none';
    
    if (data.error) {
      showError(data.error);
      return;
    }

    // Store current data
    currentData = data;
    
    // Add to history
    addToHistory(data);
    
    // Display results
    displayResults(data);
    
  } catch (err) {
    loadingIndicator.style.display = 'none';
    showError(`${t('error')}: ${err.message}`);
  }
}

// Display Results
function displayResults(data) {
  const timestamp = new Date(data.scraped_at).toLocaleString(currentLang === 'tk' ? 'tk-TM' : 'en-US');
  
  let html = `
    <div class="result-container">
      <div class="result-header">
        <h3><i class="fas fa-check-circle"></i> ${t('results')}</h3>
        <div class="result-stats">
          <div class="stat-badge">
            <i class="fas fa-list"></i>
            <span>${data.count} ${t('elements')}</span>
          </div>
          <div class="stat-badge">
            <i class="fas fa-clock"></i>
            <span>${timestamp}</span>
          </div>
        </div>
      </div>
      
      <div class="export-buttons">
        <button class="btn-export" onclick="exportData('json')">
          <i class="fas fa-file-code"></i> ${t('exportJson')}
        </button>
        <button class="btn-export" onclick="exportData('csv')">
          <i class="fas fa-file-csv"></i> ${t('exportCsv')}
        </button>
        <button class="btn-export" onclick="copyToClipboard()">
          <i class="fas fa-copy"></i> ${t('copy')}
        </button>
      </div>
  `;

  // Metadata section
  if (data.metadata) {
    html += `
      <div class="metadata-section">
        <h4><i class="fas fa-info-circle"></i> ${t('pageInfo')}</h4>
        ${data.metadata.title ? `
          <div class="metadata-item">
            <strong>${t('title')}:</strong>
            ${escapeHtml(data.metadata.title)}
          </div>
        ` : ''}
        ${data.metadata.description ? `
          <div class="metadata-item">
            <strong>${t('description')}:</strong>
            ${escapeHtml(data.metadata.description)}
          </div>
        ` : ''}
        ${data.metadata.keywords ? `
          <div class="metadata-item">
            <strong>${t('keywords')}:</strong>
            ${escapeHtml(data.metadata.keywords)}
          </div>
        ` : ''}
        ${data.metadata.author ? `
          <div class="metadata-item">
            <strong>${t('author')}:</strong>
            ${escapeHtml(data.metadata.author)}
          </div>
        ` : ''}
      </div>
    `;
  }

  // Videos section
  if (data.videos && data.videos.length > 0) {
    html += `
      <div class="metadata-section">
        <h4><i class="fas fa-video"></i> ${t('videos')} (${data.videos.length})</h4>
        <div class="videos-grid">
          ${data.videos.map(video => `
            <div class="video-item">
              ${video.type === 'embed' ? `
                <iframe src="${video.src}" frameborder="0" allowfullscreen></iframe>
                <p class="video-type"><i class="fas fa-external-link-alt"></i> ${t('videoEmbed')}</p>
              ` : `
                <video controls ${video.poster ? `poster="${video.poster}"` : ''}>
                  <source src="${video.src}">
                </video>
                <p class="video-type"><i class="fas fa-file-video"></i> ${t('videoFile')}</p>
              `}
              <a href="${video.src}" target="_blank" class="video-link">
                <i class="fas fa-external-link-alt"></i> ${t('playVideo')}
              </a>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  // Audio section
  if (data.audio && data.audio.length > 0) {
    html += `
      <div class="metadata-section">
        <h4><i class="fas fa-headphones"></i> ${t('audio')} (${data.audio.length})</h4>
        <div class="audio-list">
          ${data.audio.map(audio => `
            <div class="audio-item">
              <div class="audio-player">
                <audio controls>
                  <source src="${audio.src}" type="audio/${audio.type}">
                </audio>
              </div>
              <div class="audio-info">
                ${audio.title ? `<p class="audio-title">${escapeHtml(audio.title)}</p>` : ''}
                <p class="audio-type"><i class="fas fa-file-audio"></i> ${audio.type.toUpperCase()}</p>
                <a href="${audio.src}" download class="audio-download">
                  <i class="fas fa-download"></i> ${t('downloadAudio')}
                </a>
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  // Images section
  if (data.images && data.images.length > 0) {
    html += `
      <div class="metadata-section">
        <h4><i class="fas fa-image"></i> ${t('images')} (${data.images.length})</h4>
        <div class="images-grid">
          ${data.images.map(img => `
            <div class="image-item">
              <img src="${img.src}" alt="${escapeHtml(img.alt || 'Image')}" 
                   onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22150%22 height=%22150%22%3E%3Crect fill=%22%23ddd%22 width=%22150%22 height=%22150%22/%3E%3Ctext x=%2250%25%22 y=%2250%25%22 text-anchor=%22middle%22 dy=%22.3em%22 fill=%22%23999%22%3ENo Image%3C/text%3E%3C/svg%3E'">
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  // Links section
  if (data.links && data.links.length > 0) {
    html += `
      <div class="metadata-section">
        <h4><i class="fas fa-link"></i> ${t('links')} (${data.links.length})</h4>
        <div class="links-list">
          ${data.links.map(link => `
            <div class="link-item">
              <span class="link-type ${link.type}">${t(link.type)}</span>
              <a href="${link.url}" target="_blank" title="${link.url}">
                ${escapeHtml(link.text)}
                <i class="fas fa-external-link-alt"></i>
              </a>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  // Text elements
  if (data.items && data.items.length > 0) {
    html += `
      <h4 style="margin: 1.5rem 0 1rem;"><i class="fas fa-align-left"></i> ${t('textElements')}</h4>
      <div class="items-grid">
        ${data.items.map(item => `
          <div class="item">
            <h4>&lt;${item.tag}&gt;</h4>
            <p>${escapeHtml(item.text)}</p>
            ${item.href ? `<a href="${item.href}" target="_blank">
              <i class="fas fa-external-link-alt"></i> Link
            </a>` : ''}
          </div>
        `).join('')}
      </div>
    `;
  }

  html += '</div>';
  result.innerHTML = html;
}

// Show Error
function showError(message) {
  result.innerHTML = `
    <div class="error">
      <i class="fas fa-exclamation-circle"></i>
      <div>
        <strong>${t('error')}</strong>
        <p>${escapeHtml(message)}</p>
      </div>
    </div>
  `;
}

// Export Data
async function exportData(format) {
  if (!currentData) return;
  
  try {
    const response = await fetch('/api/export', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        items: currentData.items,
        format: format
      })
    });
    
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `scrape_${Date.now()}.${format}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    showNotification(`${format.toUpperCase()} ${t('exportSuccess')}`, 'success');
  } catch (err) {
    showNotification(t('error'), 'error');
  }
}

// Copy to Clipboard
async function copyToClipboard() {
  if (!currentData) return;
  
  const text = currentData.items.map(item => 
    `[${item.tag}] ${item.text}${item.href ? ' - ' + item.href : ''}`
  ).join('\n\n');
  
  try {
    await navigator.clipboard.writeText(text);
    showNotification(t('dataCopied'), 'success');
  } catch (err) {
    showNotification(t('error'), 'error');
  }
}

// History Management
function addToHistory(data) {
  const historyItem = {
    url: data.source,
    timestamp: data.scraped_at,
    count: data.count,
    metadata: data.metadata
  };
  
  scrapingHistory.unshift(historyItem);
  
  // Keep only last 10
  if (scrapingHistory.length > 10) {
    scrapingHistory = scrapingHistory.slice(0, 10);
  }
  
  saveHistory();
}

function loadHistory() {
  const saved = localStorage.getItem('scrapingHistory');
  if (saved) {
    scrapingHistory = JSON.parse(saved);
  }
}

function saveHistory() {
  localStorage.setItem('scrapingHistory', JSON.stringify(scrapingHistory));
}

function openHistory() {
  const historyContent = document.getElementById('historyContent');
  
  if (scrapingHistory.length === 0) {
    historyContent.innerHTML = `<p class="text-muted">${t('noHistory')}</p>`;
  } else {
    historyContent.innerHTML = `
      <div style="display: grid; gap: 1rem;">
        ${scrapingHistory.map((item, index) => `
          <div class="item" style="cursor: pointer;" onclick="loadFromHistory(${index})">
            <h4>${escapeHtml(item.metadata?.title || item.url)}</h4>
            <p style="font-size: 0.9rem; color: #64748b;">
              <i class="fas fa-clock"></i> ${new Date(item.timestamp).toLocaleString(currentLang === 'tk' ? 'tk-TM' : 'en-US')}
            </p>
            <p style="font-size: 0.9rem;">
              <i class="fas fa-list"></i> ${item.count} ${t('elements')}
            </p>
          </div>
        `).join('')}
      </div>
    `;
  }
  
  historyModal.classList.add('active');
}

function closeHistory() {
  historyModal.classList.remove('active');
}

function loadFromHistory(index) {
  const item = scrapingHistory[index];
  document.getElementById('url').value = item.url;
  closeHistory();
}

// Clear Cache
async function clearCache() {
  if (!confirm(t('confirmClearCache'))) return;
  
  try {
    await fetch('/api/clear-cache', { method: 'POST' });
    showNotification(t('cacheCleared'), 'success');
  } catch (err) {
    showNotification(t('error'), 'error');
  }
}

// Show Notification
function showNotification(message, type = 'info') {
  const notification = document.createElement('div');
  notification.style.cssText = `
    position: fixed;
    top: 100px;
    right: 20px;
    background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#6366f1'};
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 8px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    z-index: 10000;
    animation: slideIn 0.3s ease;
  `;
  notification.innerHTML = `
    <div style="display: flex; align-items: center; gap: 0.75rem;">
      <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
      <span>${message}</span>
    </div>
  `;
  
  document.body.appendChild(notification);
  
  setTimeout(() => {
    notification.style.animation = 'slideOut 0.3s ease';
    setTimeout(() => notification.remove(), 300);
  }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
  @keyframes slideIn {
    from {
      transform: translateX(400px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }
  
  @keyframes slideOut {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(400px);
      opacity: 0;
    }
  }
`;
document.head.appendChild(style);

// Escape HTML
function escapeHtml(str) {
  if (!str) return '';
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

// Make functions globally available
window.toggleAdvanced = toggleAdvanced;
window.exportData = exportData;
window.copyToClipboard = copyToClipboard;
window.closeHistory = closeHistory;
window.loadFromHistory = loadFromHistory;