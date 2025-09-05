let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let currentSearchResults = [];

const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const recordBtn = document.getElementById('recordBtn');
const audioVisualizer = document.getElementById('audioVisualizer');
const suggestions = document.getElementById('suggestions');
const loadingSpinner = document.getElementById('loadingSpinner');
const results = document.getElementById('results');
const videoList = document.getElementById('videoList');
const videoPreview = document.getElementById('videoPreview');
const notification = document.getElementById('notification');

searchBtn.addEventListener('click', performTextSearch);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        performTextSearch();
    }
});

searchInput.addEventListener('input', debounce(showSuggestions, 300));

recordBtn.addEventListener('click', toggleRecording);

async function performTextSearch() {
    const query = searchInput.value.trim();
    if (!query) return;
    
    showLoading(true);
    suggestions.classList.add('hidden');
    
    try {
        const response = await fetch('/search/text', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        
        const data = await response.json();
        displayResults(data.results);
    } catch (error) {
        showNotification('Error searching. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

async function showSuggestions() {
    const query = searchInput.value.trim();
    if (query.length < 2) {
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
        div.innerHTML = `
            <span>${displayText}</span>
            <span class="confidence-badge" style="background: ${item.confidence > 0.7 ? '#2ecc71' : '#667eea'}">
                ${Math.round(item.confidence * 100)}%
            </span>
        `;
        div.addEventListener('click', () => {
            searchInput.value = item.query.split(' ')[0]; // Use base query
            performTextSearch();
        });
        suggestions.appendChild(div);
    });
    
    suggestions.classList.remove('hidden');
}

async function toggleRecording() {
    if (isRecording) {
        stopRecording();
    } else {
        startRecording();
    }
}

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };
        
        mediaRecorder.onstop = async () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            await processAudio(audioBlob);
        };
        
        mediaRecorder.start();
        isRecording = true;
        
        recordBtn.classList.add('recording');
        recordBtn.querySelector('.record-text').textContent = 'Stop Recording';
        
        showVisualizer();
    } catch (error) {
        showNotification('Microphone access denied', 'error');
    }
}

function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
        isRecording = false;
        
        recordBtn.classList.remove('recording');
        recordBtn.querySelector('.record-text').textContent = 'Start Recording';
        
        hideVisualizer();
    }
}

function showVisualizer() {
    audioVisualizer.innerHTML = '';
    for (let i = 0; i < 20; i++) {
        const span = document.createElement('span');
        span.style.animationDelay = `${i * 0.05}s`;
        span.style.height = `${Math.random() * 30 + 10}px`;
        audioVisualizer.appendChild(span);
    }
    audioVisualizer.classList.remove('hidden');
}

function hideVisualizer() {
    audioVisualizer.classList.add('hidden');
}

async function processAudio(audioBlob) {
    showLoading(true);
    
    const formData = new FormData();
    formData.append('audio', audioBlob);
    
    try {
        const response = await fetch('/search/audio', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        displayResults(data.results);
    } catch (error) {
        showNotification('Error processing audio. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

function displayResults(resultsList) {
    if (!resultsList || resultsList.length === 0) {
        videoList.innerHTML = '<p>No results found. Try different keywords or hum more clearly.</p>';
        results.classList.remove('hidden');
        return;
    }
    
    currentSearchResults = resultsList;
    videoList.innerHTML = '';
    
    resultsList.forEach((video, index) => {
        const div = document.createElement('div');
        div.className = 'video-item';
        div.innerHTML = `
            <img src="${video.thumbnail}" alt="${video.title}" class="video-thumbnail">
            <div class="video-info">
                <div class="video-title">${video.title}</div>
                <div class="video-channel">${video.channel}</div>
                <div class="video-description">${video.description || ''}</div>
            </div>
        `;
        div.addEventListener('click', () => showVideoPreview(video));
        videoList.appendChild(div);
    });
    
    results.classList.remove('hidden');
}

function showVideoPreview(video) {
    document.getElementById('previewTitle').textContent = video.title;
    document.getElementById('videoFrame').src = `https://www.youtube.com/embed/${video.video_id}?autoplay=1`;
    
    videoPreview.classList.remove('hidden');
    
    document.getElementById('acceptBtn').onclick = () => acceptVideo(video);
    document.getElementById('rejectBtn').onclick = closeVideoPreview;
}

function closeVideoPreview() {
    document.getElementById('videoFrame').src = '';
    videoPreview.classList.add('hidden');
}

async function acceptVideo(video) {
    try {
        const response = await fetch(`/accept/${video.video_id}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video })
        });
        
        if (response.ok) {
            showNotification('Song accepted! Enjoy your music!', 'success');
            closeVideoPreview();
            setTimeout(() => {
                window.open(video.url, '_blank');
            }, 500);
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
    notification.style.background = type === 'error' ? '#e74c3c' : '#2ecc71';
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