import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY', '')
    MAX_RESULTS = int(os.getenv('MAX_RESULTS', 5))
    MODEL_PATH = os.getenv('MODEL_PATH', './data/model_weights/')
    
    HOST = '0.0.0.0'
    PORT = 8000
    
    AUDIO_SAMPLE_RATE = 22050
    MAX_AUDIO_LENGTH = 30  
    
    ALLOWED_AUDIO_FORMATS = ['.wav', '.mp3', '.webm', '.ogg', '.m4a']
    MAX_FILE_SIZE = 10 * 1024 * 1024  
    
    CORS_ORIGINS = ["*"]
    
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

config = Config()