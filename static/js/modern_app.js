// Modern YouTube AI Search App
let currentResults = [];
let excludedVideos = [];
let currentQuery = '';

// DOM Elements
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const loadingState = document.getElementById('loadingState');
const resultsSection = document.getElementById('resultsSection');
const resultsGrid = document.getElementById('resultsGrid');
const videoModal = document.getElementById('videoModal');
const toast = document.getElementById('toast');

// Event Listeners
searchBtn.addEventListener('click', performSearch);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') performSearch();
});

// Auto-focus search on load
window.addEventListener('DOMContentLoaded', () => {
    searchInput.focus();
});

// Close modal on backdrop click
document.querySelector('.modal-backdrop')?.addEventListener('click', closeModal);
document.querySelector('.modal-close')?.addEventListener('click', closeModal);

async function performSearch() {
    currentQuery = searchInput.value.trim();
    if (!currentQuery) {
        showToast('Please enter something to search', 'error');
        return;
    }
    
    showLoading(true);
    resultsSection.classList.add('hidden');
    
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
    } catch (error) {
        showToast('Something went wrong. Please try again.', 'error');
        console.error('Search error:', error);
    } finally {
        showLoading(false);
    }
}

function displayResults(results) {
    if (!results || results.length === 0) {
        resultsGrid.innerHTML = `
            <div style="grid-column: 1/-1; text-align: center; padding: 3rem;">
                <p style="color: var(--text-secondary); font-size: 1.1rem;">
                    No results found. Try different keywords.
                </p>
                ${excludedVideos.length > 0 ? 
                    '<button onclick="clearExclusions()" class="btn-secondary" style="margin-top: 1rem;">Reset search</button>' 
                    : ''}
            </div>`;
        resultsSection.classList.remove('hidden');
        return;
    }
    
    currentResults = results;
    resultsGrid.innerHTML = '';
    
    results.forEach(video => {
        const card = createResultCard(video);
        resultsGrid.appendChild(card);
    });
    
    resultsSection.classList.remove('hidden');
    
    // Smooth scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function createResultCard(video) {
    const card = document.createElement('div');
    card.className = 'result-card';
    card.id = `video-${video.video_id}`;
    
    card.innerHTML = `
        <img src="${video.thumbnail}" 
             alt="${video.title}" 
             class="card-thumbnail"
             onclick="previewVideo('${video.video_id}')"
             onerror="this.src='https://via.placeholder.com/320x180/1E2132/9CA3AF?text=No+Image'">
        <div class="card-content">
            <div class="card-title" onclick="previewVideo('${video.video_id}')">${video.title}</div>
            <div class="card-channel">${video.channel}</div>
            <div class="card-actions">
                <button class="card-btn accept" onclick="acceptVideo('${video.video_id}')">
                    ✓ Accept
                </button>
                <button class="card-btn reject" onclick="rejectVideo('${video.video_id}')">
                    × Wrong
                </button>
            </div>
        </div>
    `;
    
    return card;
}

async function rejectVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Silently teach AI (no status display)
    try {
        await fetch(`/reject/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error('Error teaching AI:', error);
    }
    
    // Add to excluded list
    if (!excludedVideos.includes(videoId)) {
        excludedVideos.push(videoId);
    }
    
    // Animate removal
    const card = document.getElementById(`video-${videoId}`);
    if (card) {
        card.style.transition = 'all 0.3s ease';
        card.style.opacity = '0';
        card.style.transform = 'scale(0.9)';
        
        setTimeout(() => {
            card.remove();
            
            // Check if any results left
            const remaining = document.querySelectorAll('.result-card');
            if (remaining.length === 0) {
                showToast('Finding different results...', 'info');
                performSearch();
            }
        }, 300);
    }
}

async function acceptVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Silently teach AI
    try {
        await fetch(`/accept/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error('Error teaching AI:', error);
    }
    
    showToast('Perfect! Opening video...', 'success');
    
    // Open video in new tab
    setTimeout(() => {
        window.open(video.url, '_blank');
        excludedVideos = [];
    }, 500);
}

function previewVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    document.getElementById('modalTitle').textContent = video.title;
    document.getElementById('videoFrame').src = `https://www.youtube.com/embed/${videoId}?autoplay=1`;
    
    videoModal.classList.remove('hidden');
    
    // Set up modal buttons
    document.getElementById('acceptBtn').onclick = () => {
        closeModal();
        acceptVideo(videoId);
    };
    
    document.getElementById('rejectBtn').onclick = () => {
        closeModal();
        rejectVideo(videoId);
    };
}

function closeModal() {
    videoModal.classList.add('hidden');
    document.getElementById('videoFrame').src = '';
}

function clearExclusions() {
    excludedVideos = [];
    showToast('Search reset', 'info');
    performSearch();
}

function showLoading(show) {
    if (show) {
        loadingState.classList.remove('hidden');
    } else {
        loadingState.classList.add('hidden');
    }
}

function showToast(message, type = 'info') {
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

// Make functions globally accessible
window.previewVideo = previewVideo;
window.acceptVideo = acceptVideo;
window.rejectVideo = rejectVideo;
window.clearExclusions = clearExclusions;