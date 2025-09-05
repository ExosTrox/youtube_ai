// Luxury App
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
});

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
        showToast('Please enter a search');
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
        showToast('Connection error');
        console.error(error);
    } finally {
        loader.classList.add('hidden');
    }
}

function displayResults(videos) {
    if (!videos || videos.length === 0) {
        resultsGrid.innerHTML = `
            <div style="grid-column: 1/-1; text-align: center; padding: 4rem;">
                <p style="color: var(--text-gray); font-size: 0.875rem; letter-spacing: 0.2rem; text-transform: uppercase;">
                    No results found
                </p>
                ${excludedVideos.length > 0 ? 
                    '<button onclick="resetSearch()" class="btn-luxury" style="margin-top: 2rem;">Reset Search</button>' 
                    : ''}
            </div>`;
    } else {
        currentResults = videos;
        resultsGrid.innerHTML = '';
        
        videos.forEach((video, index) => {
            setTimeout(() => {
                const card = createCard(video);
                resultsGrid.appendChild(card);
                card.style.opacity = '0';
                card.style.transform = 'translateY(20px)';
                setTimeout(() => {
                    card.style.transition = 'all 0.5s ease';
                    card.style.opacity = '1';
                    card.style.transform = 'translateY(0)';
                }, 50);
            }, index * 100);
        });
    }
    
    results.classList.remove('hidden');
}

function createCard(video) {
    const card = document.createElement('div');
    card.className = 'luxury-card';
    card.id = `card-${video.video_id}`;
    
    card.innerHTML = `
        <img src="${video.thumbnail}" 
             alt="${video.title}" 
             class="card-image-luxury"
             onclick="showPreview('${video.video_id}')"
             onerror="this.src='data:image/svg+xml,%3Csvg xmlns=\\"http://www.w3.org/2000/svg\\" viewBox=\\"0 0 320 200\\"%3E%3Crect fill=\\"%231A1A1A\\" width=\\"320\\" height=\\"200\\"%2F%3E%3Ctext x=\\"50%25\\" y=\\"50%25\\" fill=\\"%23888\\" text-anchor=\\"middle\\" dy=\\".3em\\" font-family=\\"serif\\"%3ENo Preview%3C/text%3E%3C/svg%3E'">
        <div class="card-content-luxury">
            <h3 class="card-title-luxury">${video.title}</h3>
            <p class="card-subtitle-luxury">${video.channel}</p>
            <div class="card-actions-luxury">
                <button class="btn-luxury" onclick="acceptVideo('${video.video_id}')">
                    Accept
                </button>
                <button class="btn-luxury" onclick="rejectVideo('${video.video_id}')">
                    Decline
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
    
    // Elegant removal animation
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.animation = 'luxury-remove 0.5s ease forwards';
        setTimeout(() => {
            card.remove();
            
            const remaining = document.querySelectorAll('.luxury-card');
            if (remaining.length === 0) {
                showToast('Searching...');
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
    
    showToast('Selected');
    
    // Success animation
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.borderColor = 'var(--gold)';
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
    showToast('Reset');
    performSearch();
}

function showToast(message) {
    const toastText = toast.querySelector('.toast-text');
    toastText.textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 2000);
}

// Global functions
window.showPreview = showPreview;
window.closePreview = closePreview;
window.acceptVideo = acceptVideo;
window.rejectVideo = rejectVideo;
window.resetSearch = resetSearch;