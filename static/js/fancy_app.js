// Fancy WAVE App
let currentResults = [];
let excludedVideos = [];
let currentQuery = '';

// DOM Elements
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const loader = document.getElementById('loader');
const results = document.getElementById('results');
const resultsGrid = document.getElementById('resultsGrid');
const preview = document.getElementById('preview');
const toast = document.getElementById('toast');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    searchInput.focus();
    addSearchEffects();
});

// Search effects
function addSearchEffects() {
    searchInput.addEventListener('focus', () => {
        document.querySelector('.search-glow').style.opacity = '1';
    });
    
    searchInput.addEventListener('blur', () => {
        document.querySelector('.search-glow').style.opacity = '0';
    });
}

// Event Listeners
searchBtn.addEventListener('click', performSearch);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        performSearch();
    }
});

async function performSearch() {
    currentQuery = searchInput.value.trim();
    if (!currentQuery) {
        showToast('✨ Type something magical');
        return;
    }
    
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
        showToast('⚡ Connection lost to the universe');
        console.error(error);
    } finally {
        loader.classList.add('hidden');
    }
}

function displayResults(videos) {
    if (!videos || videos.length === 0) {
        resultsGrid.innerHTML = `
            <div style="grid-column: 1/-1; text-align: center; padding: 4rem;">
                <p style="color: rgba(255,255,255,0.5); font-size: 1.2rem;">
                    Nothing found in this dimension
                </p>
                ${excludedVideos.length > 0 ? 
                    '<button onclick="resetSearch()" class="btn-glass" style="margin-top: 2rem;">Reset universe</button>' 
                    : ''}
            </div>`;
    } else {
        currentResults = videos;
        resultsGrid.innerHTML = '';
        
        videos.forEach((video, index) => {
            setTimeout(() => {
                const card = createCard(video);
                resultsGrid.appendChild(card);
                card.style.animation = 'fadeInUp 0.6s ease forwards';
            }, index * 100);
        });
    }
    
    results.classList.remove('hidden');
}

function createCard(video) {
    const card = document.createElement('div');
    card.className = 'result-card';
    card.id = `card-${video.video_id}`;
    
    card.innerHTML = `
        <img src="${video.thumbnail}" 
             alt="${video.title}" 
             class="card-image"
             onclick="showPreview('${video.video_id}')"
             onerror="this.src='data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180"%3E%3Crect fill="%23111" width="320" height="180"/%3E%3Ctext x="50%25" y="50%25" fill="%23555" text-anchor="middle" dy=".3em" font-family="sans-serif"%3ENo Preview%3C/text%3E%3C/svg%3E'">
        <div class="card-body">
            <div class="card-title">${video.title}</div>
            <div class="card-artist">${video.channel}</div>
            <div class="card-actions">
                <button class="card-btn" onclick="acceptVideo('${video.video_id}')">
                    <span>Accept</span>
                </button>
                <button class="card-btn" onclick="rejectVideo('${video.video_id}')">
                    <span>Wrong</span>
                </button>
            </div>
        </div>
    `;
    
    return card;
}

async function rejectVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Teach AI silently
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
    
    // Fancy removal animation
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.animation = 'dissolve 0.5s ease forwards';
        setTimeout(() => {
            card.remove();
            
            const remaining = document.querySelectorAll('.result-card');
            if (remaining.length === 0) {
                showToast('🌊 Searching deeper...');
                performSearch();
            }
        }, 500);
    }
}

async function acceptVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Teach AI silently
    try {
        await fetch(`/accept/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error(error);
    }
    
    showToast('✨ Perfect match');
    
    // Fancy success animation
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.animation = 'success-glow 0.5s ease';
    }
    
    setTimeout(() => {
        window.open(video.url, '_blank');
        excludedVideos = [];
    }, 500);
}

function showPreview(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    document.getElementById('previewTitle').textContent = video.title;
    document.getElementById('videoFrame').src = `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0`;
    
    preview.classList.remove('hidden');
    
    document.getElementById('acceptBtn').onclick = () => {
        closePreview();
        acceptVideo(videoId);
    };
    
    document.getElementById('rejectBtn').onclick = () => {
        closePreview();
        rejectVideo(videoId);
    };
}

function closePreview() {
    preview.classList.add('hidden');
    document.getElementById('videoFrame').src = '';
}

function resetSearch() {
    excludedVideos = [];
    showToast('🔄 Universe reset');
    performSearch();
}

function showToast(message) {
    const toastText = toast.querySelector('.toast-text');
    toastText.textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

// Global functions
window.showPreview = showPreview;
window.closePreview = closePreview;
window.acceptVideo = acceptVideo;
window.rejectVideo = rejectVideo;
window.resetSearch = resetSearch;

// Add CSS animation
const style = document.createElement('style');
style.textContent = `
    @keyframes dissolve {
        to {
            opacity: 0;
            transform: scale(0.8) rotateZ(10deg);
            filter: blur(10px);
        }
    }
    
    @keyframes success-glow {
        0% { box-shadow: 0 0 0 0 rgba(139, 0, 255, 0.7); }
        50% { box-shadow: 0 0 30px 10px rgba(139, 0, 255, 0.3); }
        100% { box-shadow: 0 0 0 0 rgba(139, 0, 255, 0); }
    }
`;
document.head.appendChild(style);