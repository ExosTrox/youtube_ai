from typing import List, Dict, Optional, Tuple
import json
import os

class SongMatcher:
    def __init__(self):
        self.lyrics_patterns = self._load_lyrics_patterns()
        
    def _load_lyrics_patterns(self) -> Dict:
        patterns = {
            'na na': ['havana', 'hey jude', 'na na na', 'my chemical romance'],
            'oh na na': ['havana camila cabello', 'rihanna whats my name'],
            'o na na': ['havana camila cabello', 'rihanna whats my name'],
            'la la': ['naughty boy la la la', 'shakira la la la', 'lala song'],
            'hey hey': ['hey soul sister', 'hey ya', 'hey brother'],
            'oh oh': ['oh oh oh', 'usher oh my god', 'oh carol'],
            'yeah yeah': ['yeah usher', 'yeah yeah yeahs'],
            'do do': ['baby shark', 'de do do do de da da da police'],
            'sha la': ['sha la la', 'manfred mann'],
            'boom boom': ['boom boom pow', 'vengaboys boom boom'],
            'dum dum': ['dum dum girls', 'brenda lee dum dum']
        }
        return patterns
    
    def match_text_query(self, text: str) -> List[Dict]:
        text_lower = text.lower().strip()
        matches = []
        
        for pattern, suggestions in self.lyrics_patterns.items():
            if pattern in text_lower:
                for suggestion in suggestions:
                    matches.append({
                        'query': suggestion,
                        'confidence': 0.8 if pattern == text_lower else 0.6,
                        'type': 'lyrics',
                        'original_pattern': pattern
                    })
        
        if not matches and len(text_lower) > 3:
            matches.append({
                'query': f'{text} lyrics',
                'confidence': 0.5,
                'type': 'direct_search'
            })
        
        return sorted(matches, key=lambda x: x['confidence'], reverse=True)[:5]
    
    def match_audio_features(self, audio_features: Dict) -> List[Dict]:
        search_suggestions = []
        
        tempo = audio_features.get('tempo', 120)
        pitch_mean = audio_features.get('pitch', {}).get('mean_pitch', 0)
        
        if tempo > 140:
            search_suggestions.append({
                'query': 'upbeat pop songs',
                'confidence': 0.7,
                'type': 'genre'
            })
        elif tempo < 80:
            search_suggestions.append({
                'query': 'slow ballad songs',
                'confidence': 0.7,
                'type': 'genre'
            })
        
        if pitch_mean > 300:
            search_suggestions.append({
                'query': 'female vocalist songs',
                'confidence': 0.6,
                'type': 'artist'
            })
        elif pitch_mean > 0 and pitch_mean < 200:
            search_suggestions.append({
                'query': 'male vocalist songs',
                'confidence': 0.6,
                'type': 'artist'
            })
        
        return search_suggestions
    
    def combine_results(self, audio_matches: List[Dict], text_matches: List[Dict]) -> List[Dict]:
        combined = []
        seen_queries = set()
        
        for match in text_matches + audio_matches:
            if match['query'] not in seen_queries:
                combined.append(match)
                seen_queries.add(match['query'])
        
        return combined[:10]