// Better App
let currentResults = [];
let excludedVideos = [];
let currentQuery = '';
let currentVideoId = null;

// DOM Elements
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const loading = document.getElementById('loading');
const results = document.getElementById('results');
const resultsContainer = document.getElementById('resultsContainer');
const modal = document.getElementById('videoModal');
const message = document.getElementById('message');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    searchInput.focus();
    
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            search();
        }
    });
    
    searchBtn.addEventListener('click', search);
});

// Search function
async function search() {
    currentQuery = searchInput.value.trim();
    if (!currentQuery) {
        showMessage('Please type something to search');
        return;
    }
    
    results.classList.add('hidden');
    loading.classList.remove('hidden');
    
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
        showResults(data.results);
    } catch (error) {
        showMessage('Search error. Please try again.');
        console.error(error);
    } finally {
        loading.classList.add('hidden');
    }
}

// Show results
function showResults(videos) {
    if (!videos || videos.length === 0) {
        resultsContainer.innerHTML = `
            <div style="grid-column: 1/-1; text-align: center; padding: 2rem;">
                <p style="color: var(--text-light);">No songs found</p>
                ${excludedVideos.length > 0 ? 
                    '<button onclick="resetSearch()" class="chip" style="margin-top: 1rem;">Start Over</button>' 
                    : ''}
            </div>`;
    } else {
        currentResults = videos;
        resultsContainer.innerHTML = '';
        
        videos.forEach((video, index) => {
            setTimeout(() => {
                const card = createCard(video);
                resultsContainer.appendChild(card);
            }, index * 50);
        });
    }
    
    results.classList.remove('hidden');
}

// Create card
function createCard(video) {
    const card = document.createElement('div');
    card.className = 'song-card';
    card.id = `card-${video.video_id}`;
    
    card.innerHTML = `
        <img src="${video.thumbnail}" 
             alt="${video.title}" 
             class="song-thumbnail"
             loading="lazy"
             onclick="playVideo('${video.video_id}')"
             onerror="this.src='data:image/svg+xml,%3Csvg xmlns=\\"http://www.w3.org/2000/svg\\" viewBox=\\"0 0 320 180\\"%3E%3Crect fill=\\"%23F9FAFB\\" width=\\"320\\" height=\\"180\\"%2F%3E%3Ctext x=\\"50%25\\" y=\\"50%25\\" fill=\\"%236B7280\\" text-anchor=\\"middle\\" dy=\\".3em\\" font-size=\\"14\\"%3ENo Image%3C/text%3E%3C/svg%3E'">
        <div class="song-info">
            <div class="song-title">${video.title}</div>
            <div class="song-artist">${video.channel}</div>
            <div class="song-buttons">
                <button class="song-btn song-btn-accept" onclick="acceptVideo('${video.video_id}')">
                    Accept
                </button>
                <button class="song-btn song-btn-reject" onclick="rejectVideo('${video.video_id}')">
                    Reject
                </button>
            </div>
        </div>
    `;
    
    return card;
}

// Play video
function playVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    currentVideoId = videoId;
    document.getElementById('videoTitle').textContent = video.title;
    document.getElementById('videoChannel').textContent = video.channel;
    document.getElementById('videoPlayer').src = `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0`;
    
    modal.classList.remove('hidden');
}

// Close modal
function closeModal() {
    modal.classList.add('hidden');
    document.getElementById('videoPlayer').src = '';
    currentVideoId = null;
}

// Accept video
async function acceptVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Send to AI
    try {
        await fetch(`/accept/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error(error);
    }
    
    showMessage('Great choice! Opening video...');
    
    // Highlight card
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.border = '2px solid var(--secondary)';
        card.style.boxShadow = '0 0 20px rgba(16, 185, 129, 0.3)';
    }
    
    // Open video
    setTimeout(() => {
        window.open(video.url, '_blank');
        excludedVideos = [];
    }, 800);
}

// Reject video  
async function rejectVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Send to AI
    try {
        await fetch(`/reject/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error(error);
    }
    
    if (!excludedVideos.includes(videoId)) {
        excludedVideos.push(videoId);
    }
    
    // Remove card
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.animation = 'cardOut 0.3s ease forwards';
        setTimeout(() => {
            card.remove();
            
            const remaining = document.querySelectorAll('.song-card');
            if (remaining.length === 0) {
                showMessage('Looking for more songs...');
                search();
            }
        }, 300);
    }
}

// Modal actions
function selectVideo() {
    if (currentVideoId) {
        closeModal();
        acceptVideo(currentVideoId);
    }
}

function wrongVideo() {
    if (currentVideoId) {
        closeModal();
        rejectVideo(currentVideoId);
    }
}

// Quick search
function doSearch(query) {
    searchInput.value = query;
    search();
}

// Reset search
function resetSearch() {
    excludedVideos = [];
    currentQuery = '';
    searchInput.value = '';
    resultsContainer.innerHTML = '';
    results.classList.add('hidden');
    searchInput.focus();
}

// Show message
function showMessage(text) {
    const messageText = document.getElementById('messageText');
    messageText.textContent = text;
    message.classList.remove('hidden');
    
    setTimeout(() => {
        message.classList.add('hidden');
    }, 3000);
}

// Global functions
window.playVideo = playVideo;
window.closeModal = closeModal;
window.acceptVideo = acceptVideo;
window.rejectVideo = rejectVideo;
window.selectVideo = selectVideo;
window.wrongVideo = wrongVideo;
window.doSearch = doSearch;
window.resetSearch = resetSearch;