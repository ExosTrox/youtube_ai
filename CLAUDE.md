# YouTube AI Search Engine

## Project Overview
An intelligent YouTube search engine that uses AI to identify songs from humming, whistling, or other audio inputs. The system provides real-time search suggestions and video previews.

## Technical Stack
- **Backend**: Python with FastAPI
- **AI/ML**: TensorFlow/PyTorch for audio processing, Librosa for audio feature extraction
- **Frontend**: HTML/CSS/JavaScript with modern UI
- **APIs**: YouTube Data API v3, Google Cloud Speech-to-Text (optional)
- **Audio Processing**: Librosa, PyDub, SoundFile

## Key Features
1. **Audio Input Recognition**: Accept humming, singing, or whistling input
2. **AI-Powered Matching**: Use machine learning to match audio to songs
3. **Real-time Suggestions**: Show search options while user is searching
4. **Video Preview**: Display YouTube video with accept/reject options
5. **Simple Interface**: Clean, YouTube-like search interface

## Project Structure
```
youtube_ai/
├── app.py                  # Main FastAPI application
├── requirements.txt        # Python dependencies
├── config.py              # Configuration settings
├── models/
│   ├── __init__.py
│   ├── audio_model.py     # AI model for audio matching
│   └── feature_extractor.py # Audio feature extraction
├── services/
│   ├── __init__.py
│   ├── youtube_service.py # YouTube API integration
│   ├── audio_processor.py # Audio processing utilities
│   └── matcher.py         # Song matching logic
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── templates/
│   └── index.html         # Main web interface
└── data/
    └── model_weights/     # Pre-trained model weights
```

## Setup Instructions
1. Install Python dependencies: `pip install -r requirements.txt`
2. Set up YouTube API credentials in config.py
3. Run the application: `python app.py`
4. Access at http://localhost:8000

## Development Commands
- Run server: `python app.py`
- Run tests: `pytest tests/`
- Format code: `black .`
- Type check: `mypy .`

## API Endpoints
- `POST /search/audio` - Submit audio for song matching
- `GET /search/suggestions` - Get real-time search suggestions
- `GET /video/{video_id}` - Get video details
- `POST /accept/{video_id}` - Accept video selection

## Audio Processing Pipeline
1. Record/upload audio input
2. Extract audio features (MFCC, spectral features)
3. Process through AI model
4. Match against song database
5. Query YouTube for matching videos
6. Return ranked results

## Environment Variables
```
YOUTUBE_API_KEY=your_api_key_here
MODEL_PATH=./data/model_weights/
MAX_RESULTS=5
```