// Premium App
let currentResults = [];
let excludedVideos = [];
let currentQuery = '';
let currentVideoId = null;

// DOM Elements
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const loader = document.getElementById('loader');
const results = document.getElementById('results');
const resultsGrid = document.getElementById('resultsGrid');
const emptyState = document.getElementById('emptyState');
const modal = document.getElementById('modal');
const toast = document.getElementById('toast');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    searchInput.focus();
    
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            performSearch();
        }
    });
    
    searchBtn.addEventListener('click', performSearch);
});

// Search
async function performSearch() {
    currentQuery = searchInput.value.trim();
    if (!currentQuery) {
        showToast('✨', 'Please enter something to search');
        return;
    }
    
    emptyState.classList.add('hidden');
    results.classList.add('hidden');
    loader.classList.remove('hidden');
    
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
        showToast('⚠️', 'Search error. Please try again.');
        console.error(error);
    } finally {
        loader.classList.add('hidden');
    }
}

// Display results
function displayResults(videos) {
    if (!videos || videos.length === 0) {
        resultsGrid.innerHTML = `
            <div style="grid-column: 1/-1; text-align: center; padding: 3rem;">
                <div class="empty-visual">
                    <div class="wave wave-1"></div>
                    <div class="wave wave-2"></div>
                    <div class="wave wave-3"></div>
                </div>
                <p style="color: var(--gray); margin-bottom: 1rem;">No songs found</p>
                ${excludedVideos.length > 0 ? 
                    '<button onclick="newSearch()" class="tag-pill">Start New Search</button>' 
                    : ''}
            </div>`;
    } else {
        currentResults = videos;
        resultsGrid.innerHTML = '';
        
        document.getElementById('resultCount').textContent = `${videos.length} songs`;
        
        videos.forEach((video, index) => {
            setTimeout(() => {
                const card = createCard(video);
                resultsGrid.appendChild(card);
                card.style.animation = 'fadeIn 0.5s ease forwards';
            }, index * 100);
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
             class="card-image"
             loading="lazy"
             onclick="showVideo('${video.video_id}')"
             onerror="this.src='data:image/svg+xml,%3Csvg xmlns=\\"http://www.w3.org/2000/svg\\" viewBox=\\"0 0 320 180\\"%3E%3Crect fill=\\"%23F3F4F6\\" width=\\"320\\" height=\\"180\\"%2F%3E%3Ctext x=\\"50%25\\" y=\\"50%25\\" fill=\\"%239CA3AF\\" text-anchor=\\"middle\\" dy=\\".3em\\" font-family=\\"Inter,sans-serif\\" font-size=\\"14\\"%3ENo Preview%3C/text%3E%3C/svg%3E'">
        <div class="card-body">
            <h3 class="card-title">${video.title}</h3>
            <p class="card-artist">${video.channel}</p>
            <div class="card-actions">
                <button class="card-btn card-btn-primary" onclick="acceptVideo('${video.video_id}')">
                    Accept
                </button>
                <button class="card-btn card-btn-secondary" onclick="rejectVideo('${video.video_id}')">
                    Not This
                </button>
            </div>
        </div>
    `;
    
    return card;
}

// Show video
function showVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    currentVideoId = videoId;
    document.getElementById('modalTitle').textContent = video.title;
    document.getElementById('modalArtist').textContent = video.channel;
    document.getElementById('videoFrame').src = `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0`;
    
    modal.classList.remove('hidden');
}

// Close video
function closeVideo() {
    modal.classList.add('hidden');
    document.getElementById('videoFrame').src = '';
    currentVideoId = null;
}

// Accept video
async function acceptVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    try {
        await fetch(`/accept/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error(error);
    }
    
    showToast('✅', 'Perfect choice!');
    
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.background = 'linear-gradient(135deg, #DDD6FE, #F3E8FF)';
        card.style.transform = 'scale(1.05)';
    }
    
    setTimeout(() => {
        window.open(video.url, '_blank');
        excludedVideos = [];
    }, 800);
}

// Reject video
async function rejectVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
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
    
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.animation = 'fadeOut 0.5s ease forwards';
        setTimeout(() => {
            card.remove();
            
            const remaining = document.querySelectorAll('.song-card');
            if (remaining.length === 0) {
                showToast('🔍', 'Searching for more...');
                performSearch();
            } else {
                document.getElementById('resultCount').textContent = `${remaining.length} songs`;
            }
        }, 500);
    }
}

// Accept/Reject from modal
function acceptSong() {
    if (currentVideoId) {
        closeVideo();
        acceptVideo(currentVideoId);
    }
}

function rejectSong() {
    if (currentVideoId) {
        closeVideo();
        rejectVideo(currentVideoId);
    }
}

// Search tag
function searchTag(query) {
    searchInput.value = query;
    performSearch();
}

// New search
function newSearch() {
    excludedVideos = [];
    currentQuery = '';
    searchInput.value = '';
    resultsGrid.innerHTML = '';
    results.classList.add('hidden');
    emptyState.classList.remove('hidden');
    searchInput.focus();
}

// Show toast
function showToast(icon, text) {
    document.getElementById('toastIcon').textContent = icon;
    document.getElementById('toastText').textContent = text;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

// Add fadeOut animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        to {
            opacity: 0;
            transform: scale(0.95) translateY(-10px);
        }
    }
`;
document.head.appendChild(style);

// Global functions
window.showVideo = showVideo;
window.closeVideo = closeVideo;
window.acceptVideo = acceptVideo;
window.rejectVideo = rejectVideo;
window.acceptSong = acceptSong;
window.rejectSong = rejectSong;
window.searchTag = searchTag;
window.newSearch = newSearch;