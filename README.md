# AI YouTube Search Engine

An intelligent YouTube search engine that can identify songs from humming, singing, or typing lyrics.

## Features

- **Text Search**: Type lyrics like "oh na na" or "la la la" to find songs
- **Audio Recognition**: Hum or sing to identify songs
- **Real-time Suggestions**: Get search suggestions as you type
- **Video Preview**: Preview YouTube videos before accepting
- **Simple Interface**: Clean, YouTube-like search experience

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure YouTube API (optional):**
   - Edit `.env` file and add your YouTube API key
   - If no API key is provided, the app will use youtube-search-python

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access the application:**
   - Open your browser at http://localhost:8000
   - The app runs on port 8000 by default

## Usage

### Text Search
- Type lyrics or song phrases in the search box
- Examples: "oh na na", "la la la", "hey hey hey"
- Press Enter or click Search

### Audio Search
- Click the microphone button
- Hum, sing, or whistle the melody
- Click stop when done
- The AI will analyze and find matching songs

### Video Preview
- Click on any search result to preview
- Accept if it's the right song
- Reject to continue searching

## Technical Details

- **Backend**: FastAPI (Python)
- **AI/ML**: PyTorch for audio processing
- **Audio**: Librosa for feature extraction
- **Frontend**: Vanilla JavaScript with modern CSS

## API Documentation

Once running, visit http://localhost:8000/docs for interactive API documentation.

## Requirements

- Python 3.8+
- Modern web browser with microphone access
- Optional: YouTube Data API key for enhanced search