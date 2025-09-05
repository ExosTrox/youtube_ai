import numpy as np
import librosa
import torch
import torchaudio
from typing import Optional, Tuple, List
import soundfile as sf
import io
import base64

class AudioProcessor:
    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate
        self.n_mfcc = 13
        self.n_fft = 2048
        self.hop_length = 512
        
    def process_audio_input(self, audio_data: bytes) -> dict:
        try:
            audio, sr = librosa.load(io.BytesIO(audio_data), sr=self.sample_rate)
            
            features = {
                'mfcc': self.extract_mfcc(audio),
                'chroma': self.extract_chroma(audio),
                'spectral_centroid': self.extract_spectral_centroid(audio),
                'tempo': self.extract_tempo(audio),
                'pitch': self.extract_pitch_features(audio)
            }
            
            return features
        except Exception as e:
            raise ValueError(f"Error processing audio: {str(e)}")
    
    def extract_mfcc(self, audio: np.ndarray) -> np.ndarray:
        mfccs = librosa.feature.mfcc(
            y=audio,
            sr=self.sample_rate,
            n_mfcc=self.n_mfcc
        )
        return mfccs.mean(axis=1)
    
    def extract_chroma(self, audio: np.ndarray) -> np.ndarray:
        chroma = librosa.feature.chroma_stft(
            y=audio,
            sr=self.sample_rate,
            n_fft=self.n_fft,
            hop_length=self.hop_length
        )
        return chroma.mean(axis=1)
    
    def extract_spectral_centroid(self, audio: np.ndarray) -> float:
        spectral_centroids = librosa.feature.spectral_centroid(
            y=audio,
            sr=self.sample_rate
        )
        return float(spectral_centroids.mean())
    
    def extract_tempo(self, audio: np.ndarray) -> float:
        tempo, _ = librosa.beat.beat_track(y=audio, sr=self.sample_rate)
        return float(tempo)
    
    def extract_pitch_features(self, audio: np.ndarray) -> dict:
        pitches, magnitudes = librosa.piptrack(
            y=audio,
            sr=self.sample_rate,
            fmin=80,
            fmax=400
        )
        
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                pitch_values.append(pitch)
        
        if pitch_values:
            return {
                'mean_pitch': np.mean(pitch_values),
                'pitch_variance': np.var(pitch_values),
                'pitch_range': max(pitch_values) - min(pitch_values)
            }
        return {'mean_pitch': 0, 'pitch_variance': 0, 'pitch_range': 0}
    
    def audio_to_base64(self, audio_path: str) -> str:
        with open(audio_path, 'rb') as audio_file:
            return base64.b64encode(audio_file.read()).decode('utf-8')