let currentSearchResults = [];
let excludedVideos = [];
let currentQuery = '';

const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const suggestions = document.getElementById('suggestions');
const loadingSpinner = document.getElementById('loadingSpinner');
const results = document.getElementById('results');
const videoList = document.getElementById('videoList');
const videoPreview = document.getElementById('videoPreview');
const notification = document.getElementById('notification');
const excludedCount = document.getElementById('excludedCount');
const refreshBtn = document.getElementById('refreshSearchBtn');

searchBtn.addEventListener('click', performSearch);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        performSearch();
    }
});

searchInput.addEventListener('input', debounce(showSuggestions, 300));

async function performSearch() {
    currentQuery = searchInput.value.trim();
    if (!currentQuery) return;
    
    showLoading(true);
    suggestions.classList.add('hidden');
    
    try {
        const response = await fetch('/search/enhanced', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                query: currentQuery,
                excluded_ids: excludedVideos 
            })
        });
        
        const data = await response.json();
        displayResults(data.results);
        
        // Show AI analysis in console for debugging
        if (data.ai_analysis) {
            console.log('🤖 AI Analysis:', data.ai_analysis);
        }
    } catch (error) {
        showNotification('Error searching. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

async function showSuggestions() {
    const query = searchInput.value.trim();
    if (query.length < 1) {
        suggestions.classList.add('hidden');
        return;
    }
    
    try {
        const response = await fetch('/search/suggestions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        
        const data = await response.json();
        displaySuggestions(data.suggestions);
    } catch (error) {
        console.error('Error fetching suggestions:', error);
    }
}

function displaySuggestions(suggestionList) {
    if (!suggestionList || suggestionList.length === 0) {
        suggestions.classList.add('hidden');
        return;
    }
    
    suggestions.innerHTML = '<div style="font-size: 11px; color: #666; margin-bottom: 8px;">🧠 AI Suggestions:</div>';
    suggestionList.forEach(item => {
        const div = document.createElement('div');
        div.className = 'suggestion-item';
        const displayText = item.display || item.query;
        const bgColor = item.confidence > 0.7 ? '#2ecc71' : 
                       item.confidence > 0.5 ? '#667eea' : '#95a5a6';
        
        div.innerHTML = `
            <span>${displayText}</span>
            <span class="confidence-badge" style="background: ${bgColor}">
                ${Math.round(item.confidence * 100)}%
            </span>
        `;
        div.addEventListener('click', () => {
            searchInput.value = currentQuery; // Keep original query
            performSearch();
        });
        suggestions.appendChild(div);
    });
    
    suggestions.classList.remove('hidden');
}

function displayResults(resultsList) {
    if (!resultsList || resultsList.length === 0) {
        videoList.innerHTML = `
            <div style="text-align: center; padding: 40px; color: #666;">
                <p style="font-size: 18px; margin-bottom: 10px;">No results found</p>
                <p>Try different keywords or remove some filters</p>
                ${excludedVideos.length > 0 ? 
                    '<button id="clearExclusions" class="refresh-search-btn" style="margin-top: 20px;">Clear Exclusions & Search Again</button>' 
                    : ''}
            </div>`;
        
        if (excludedVideos.length > 0) {
            document.getElementById('clearExclusions').addEventListener('click', clearExclusions);
        }
        
        results.classList.remove('hidden');
        return;
    }
    
    currentSearchResults = resultsList;
    videoList.innerHTML = '';
    
    // Update excluded count
    if (excludedVideos.length > 0) {
        document.querySelector('.results-header').innerHTML = `
            <h2>Search Results</h2>
            <span class="excluded-count">🚫 ${excludedVideos.length} excluded</span>
        `;
    }
    
    resultsList.forEach((video, index) => {
        const div = document.createElement('div');
        div.className = 'video-item';
        div.id = `video-${video.video_id}`;
        
        const confidenceHtml = video.ai_confidence ? 
            `<div class="video-confidence">AI: ${Math.round(video.ai_confidence * 100)}% match</div>` : '';
        
        div.innerHTML = `
            <img src="${video.thumbnail}" alt="${video.title}" class="video-thumbnail" onclick="showVideoPreview('${video.video_id}')">
            <div class="video-info" onclick="showVideoPreview('${video.video_id}')">
                <div class="video-title">${video.title}</div>
                <div class="video-channel">${video.channel}</div>
                ${confidenceHtml}
                <div class="video-description">${video.description || ''}</div>
            </div>
            <div class="video-actions">
                <button class="accept-btn-small" onclick="acceptVideo('${video.video_id}')">
                    ✓ Accept
                </button>
                <button class="delete-btn" onclick="excludeVideo('${video.video_id}')">
                    ✕ Wrong
                </button>
            </div>
        `;
        
        videoList.appendChild(div);
    });
    
    // Add refresh button if videos are excluded
    if (excludedVideos.length > 0) {
        const refreshDiv = document.createElement('div');
        refreshDiv.style.textAlign = 'center';
        refreshDiv.innerHTML = `
            <button class="refresh-search-btn" onclick="performSearch()">
                🔍 Find More Results
            </button>
        `;
        videoList.appendChild(refreshDiv);
    }
    
    results.classList.remove('hidden');
}

async function excludeVideo(videoId) {
    // Find the video info
    const video = currentSearchResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Send rejection to AI for learning
    try {
        const response = await fetch(`/reject/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                video: video,
                query: currentQuery 
            })
        });
        
        const data = await response.json();
        if (data.ai_learning) {
            console.log('🧠 AI Learning:', data.ai_learning);
            showNotification(`🧠 AI learned! (Intelligence: ${data.ai_learning.intelligence_level})`, 'info');
        }
    } catch (error) {
        console.error('Error teaching AI:', error);
    }
    
    // Add to excluded list
    if (!excludedVideos.includes(videoId)) {
        excludedVideos.push(videoId);
    }
    
    // Remove from display with animation
    const videoElement = document.getElementById(`video-${videoId}`);
    if (videoElement) {
        videoElement.style.transition = 'all 0.3s';
        videoElement.style.opacity = '0';
        videoElement.style.transform = 'translateX(-100%)';
        
        setTimeout(() => {
            videoElement.remove();
            
            // Check if any results left
            const remainingVideos = document.querySelectorAll('.video-item');
            if (remainingVideos.length === 0) {
                // Automatically search for more results
                showNotification('🔍 AI is thinking of different songs...', 'info');
                performSearch();
            }
        }, 300);
    }
}

function clearExclusions() {
    excludedVideos = [];
    showNotification('Exclusions cleared. Searching again...', 'info');
    performSearch();
}

function showVideoPreview(videoId) {
    const video = currentSearchResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    document.getElementById('previewTitle').textContent = video.title;
    document.getElementById('videoFrame').src = `https://www.youtube.com/embed/${videoId}?autoplay=1`;
    
    videoPreview.classList.remove('hidden');
    
    document.getElementById('acceptBtn').onclick = () => acceptVideo(videoId);
    document.getElementById('rejectBtn').onclick = () => {
        closeVideoPreview();
        excludeVideo(videoId);
    };
}

function closeVideoPreview() {
    document.getElementById('videoFrame').src = '';
    videoPreview.classList.add('hidden');
}

async function acceptVideo(videoId) {
    const video = currentSearchResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    try {
        const response = await fetch(`/accept/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                video: video,
                query: currentQuery 
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Show AI learning notification
            if (data.ai_learning) {
                showNotification(
                    `✅ Perfect! AI learned! (Intelligence: ${data.ai_learning.intelligence_level}, Success Rate: ${data.ai_learning.success_rate}%)`, 
                    'success'
                );
            } else {
                showNotification('✅ Perfect! Found your song!', 'success');
            }
            
            closeVideoPreview();
            
            // Open the video in a new tab
            setTimeout(() => {
                window.open(video.url, '_blank');
            }, 500);
            
            // Clear exclusions for next search
            excludedVideos = [];
        }
    } catch (error) {
        showNotification('Error accepting video', 'error');
    }
}

function showLoading(show) {
    if (show) {
        loadingSpinner.classList.remove('hidden');
        results.classList.add('hidden');
    } else {
        loadingSpinner.classList.add('hidden');
    }
}

function showNotification(message, type = 'success') {
    notification.textContent = message;
    notification.className = `notification ${type}`;
    notification.classList.remove('hidden');
    
    setTimeout(() => {
        notification.classList.add('hidden');
    }, 3000);
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Update AI status on page load
async function updateAIStatus() {
    try {
        const response = await fetch('/ai/status');
        const data = await response.json();
        
        const statusElement = document.getElementById('intelligenceLevel');
        if (statusElement) {
            statusElement.textContent = `🧠 Intelligence: ${data.status_text}`;
            
            // Add color based on intelligence level
            if (data.intelligence_level > 50) {
                statusElement.style.color = '#2ecc71'; // Green for smart AI
            } else if (data.intelligence_level > 20) {
                statusElement.style.color = '#f39c12'; // Orange for learning AI
            } else {
                statusElement.style.color = '#95a5a6'; // Gray for new AI
            }
        }
    } catch (error) {
        console.error('Error fetching AI status:', error);
    }
}

// Update AI status on page load and after each decision
document.addEventListener('DOMContentLoaded', updateAIStatus);

// Make functions globally accessible
window.excludeVideo = excludeVideo;
window.acceptVideo = acceptVideo;
window.showVideoPreview = showVideoPreview;
window.performSearch = performSearch;
window.updateAIStatus = updateAIStatus;