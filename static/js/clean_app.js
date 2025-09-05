// Clean App
let currentResults = [];
let excludedVideos = [];
let currentQuery = '';

// DOM Elements
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const loader = document.getElementById('loader');
const results = document.getElementById('results');
const resultsGrid = document.getElementById('resultsGrid');
const modal = document.getElementById('videoModal');
const toast = document.getElementById('toast');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    searchInput.focus();
    
    // Add enter key support
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            performSearch();
        }
    });
    
    searchBtn.addEventListener('click', performSearch);
});

// Search function
async function performSearch() {
    currentQuery = searchInput.value.trim();
    if (!currentQuery) {
        showToast('Please enter something to search');
        return;
    }
    
    // Hide results and show loader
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
        showToast('Error searching. Please try again.');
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
                <p style="color: var(--text-light); margin-bottom: 1rem;">No results found</p>
                ${excludedVideos.length > 0 ? 
                    '<button onclick="resetSearch()" class="btn btn-secondary">Start New Search</button>' 
                    : ''}
            </div>`;
    } else {
        currentResults = videos;
        resultsGrid.innerHTML = '';
        
        // Update result count
        document.getElementById('resultCount').textContent = `${videos.length} songs found`;
        
        // Create cards
        videos.forEach((video, index) => {
            setTimeout(() => {
                const card = createCard(video);
                resultsGrid.appendChild(card);
                card.style.animation = 'fadeIn 0.3s ease forwards';
            }, index * 50);
        });
    }
    
    results.classList.remove('hidden');
}

// Create card
function createCard(video) {
    const card = document.createElement('div');
    card.className = 'result-card';
    card.id = `card-${video.video_id}`;
    
    card.innerHTML = `
        <img src="${video.thumbnail}" 
             alt="${video.title}" 
             class="card-thumbnail"
             loading="lazy"
             onclick="showVideo('${video.video_id}')"
             onerror="this.src='data:image/svg+xml,%3Csvg xmlns=\\"http://www.w3.org/2000/svg\\" viewBox=\\"0 0 320 180\\"%3E%3Crect fill=\\"%23F8F9FA\\" width=\\"320\\" height=\\"180\\"%2F%3E%3Ctext x=\\"50%25\\" y=\\"50%25\\" fill=\\"%236C757D\\" text-anchor=\\"middle\\" dy=\\".3em\\" font-family=\\"Inter,sans-serif\\" font-size=\\"14\\"%3ENo Preview%3C/text%3E%3C/svg%3E'">
        <div class="card-body">
            <h3 class="card-title">${video.title}</h3>
            <p class="card-channel">${video.channel}</p>
            <div class="card-actions">
                <button class="card-btn card-btn-primary" onclick="acceptVideo('${video.video_id}')">
                    ✓ Accept
                </button>
                <button class="card-btn card-btn-secondary" onclick="rejectVideo('${video.video_id}')">
                    ✗ Reject
                </button>
            </div>
        </div>
    `;
    
    return card;
}

// Show video in modal
function showVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    document.getElementById('modalTitle').textContent = video.title;
    document.getElementById('modalChannel').textContent = video.channel;
    document.getElementById('videoFrame').src = `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0`;
    
    modal.classList.remove('hidden');
    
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

// Close modal
function closeModal() {
    modal.classList.add('hidden');
    document.getElementById('videoFrame').src = '';
}

// Accept video
async function acceptVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Send feedback to AI
    try {
        await fetch(`/accept/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error(error);
    }
    
    showToast('Great! Opening video...');
    
    // Highlight card
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.border = '2px solid var(--success)';
    }
    
    // Open video
    setTimeout(() => {
        window.open(video.url, '_blank');
        excludedVideos = [];
    }, 500);
}

// Reject video
async function rejectVideo(videoId) {
    const video = currentResults.find(v => v.video_id === videoId);
    if (!video) return;
    
    // Send feedback to AI
    try {
        await fetch(`/reject/${videoId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video, query: currentQuery })
        });
    } catch (error) {
        console.error(error);
    }
    
    // Add to excluded list
    if (!excludedVideos.includes(videoId)) {
        excludedVideos.push(videoId);
    }
    
    // Remove card with animation
    const card = document.getElementById(`card-${videoId}`);
    if (card) {
        card.style.animation = 'cardRemove 0.3s ease forwards';
        setTimeout(() => {
            card.remove();
            
            // Check if any cards left
            const remaining = document.querySelectorAll('.result-card');
            if (remaining.length === 0) {
                showToast('Searching for more...');
                performSearch();
            } else {
                // Update count
                document.getElementById('resultCount').textContent = `${remaining.length} songs found`;
            }
        }, 300);
    }
}

// Search for specific query
function searchFor(query) {
    searchInput.value = query;
    performSearch();
}

// Reset search
function resetSearch() {
    excludedVideos = [];
    currentQuery = '';
    searchInput.value = '';
    resultsGrid.innerHTML = '';
    results.classList.add('hidden');
    searchInput.focus();
    showToast('Search reset');
}

// Show toast
function showToast(message) {
    const toastText = document.getElementById('toastText');
    toastText.textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

// Global functions
window.showVideo = showVideo;
window.closeModal = closeModal;
window.acceptVideo = acceptVideo;
window.rejectVideo = rejectVideo;
window.searchFor = searchFor;
window.resetSearch = resetSearch;