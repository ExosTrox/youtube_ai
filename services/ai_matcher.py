from typing import List, Dict, Optional
import re
from difflib import SequenceMatcher
import itertools

class AISmartMatcher:
    def __init__(self):
        self.phonetic_patterns = self._build_phonetic_patterns()
        self.common_variations = self._build_variations()
        
    def _build_phonetic_patterns(self):
        """Build phonetic understanding of common sounds in songs"""
        return {
            'na': ['nah', 'na', 'nana', 'nanana', 'nananana'],
            'la': ['lah', 'la', 'lala', 'lalala', 'lalalala'],
            'oh': ['o', 'oh', 'ooh', 'ohh'],
            'hey': ['hey', 'hay', 'hei', 'ay'],
            'yeah': ['yeah', 'ya', 'yah', 'yea'],
            'boom': ['boom', 'bum', 'bom'],
            'sha': ['sha', 'shala', 'shalala'],
            'doo': ['doo', 'do', 'du'],
            'mmm': ['mm', 'mmm', 'mmmm', 'hmm'],
            'ooh': ['ooh', 'oo', 'u', 'uh']
        }
    
    def _build_variations(self):
        """Common song patterns that people search for"""
        return {
            'nana': ['havana camila cabello', 'na na na my chemical romance', 'hey jude beatles na na na', 
                     'rihanna whats my name oh na na', 'sha na na', 'batman theme na na na'],
            'lala': ['naughty boy la la la', 'shakira la la la brazil 2014', 'lala land songs',
                     'kylie minogue cant get you out of my head la la la', 'ashlee simpson la la'],
            'ohoh': ['usher oh my gosh', 'oh carol neil sedaka', 'beyonce crazy in love uh oh',
                     'mariah carey oh boy', 'akon oh oh oh'],
            'heyhey': ['hey soul sister train', 'outkast hey ya', 'avril lavigne hey hey you you',
                       'hey brother avicii', 'hey mama david guetta'],
            'doodoo': ['baby shark doo doo', 'de do do do police', 'strangers in the night dooby doo',
                       'lou reed walk on the wild side doo doo doo', 'rolling stones heartbreaker doo doo doo'],
            'shala': ['sha la la manfred mann', 'sha la la vengaboys', 'sha la la kiss',
                      'my girl sha la la', 'sha la la makes me happy']
        }
    
    def understand_input(self, text: str) -> List[Dict]:
        """AI-powered understanding of any text input"""
        text = text.lower().strip()
        results = []
        
        # 1. Direct phonetic matching
        phonetic_matches = self._match_phonetic(text)
        results.extend(phonetic_matches)
        
        # 2. Pattern analysis (repeated sounds)
        pattern_matches = self._analyze_pattern(text)
        results.extend(pattern_matches)
        
        # 3. Fuzzy matching with known patterns
        fuzzy_matches = self._fuzzy_match(text)
        results.extend(fuzzy_matches)
        
        # 4. Generate smart search variations
        search_variations = self._generate_search_queries(text)
        results.extend(search_variations)
        
        # 5. If still nothing, create intelligent guesses
        if not results or len(results) < 3:
            intelligent_guesses = self._intelligent_guess(text)
            results.extend(intelligent_guesses)
        
        # Remove duplicates and sort by confidence
        seen = set()
        unique_results = []
        for r in sorted(results, key=lambda x: x['confidence'], reverse=True):
            if r['query'] not in seen:
                unique_results.append(r)
                seen.add(r['query'])
        
        return unique_results[:10]
    
    def _match_phonetic(self, text: str) -> List[Dict]:
        """Match based on phonetic similarity"""
        matches = []
        
        # Check for repeated patterns
        for sound, variations in self.phonetic_patterns.items():
            for var in variations:
                if var in text:
                    # Find songs with this sound pattern
                    key = sound * min(3, max(1, text.count(var)))
                    if key in self.common_variations:
                        for song in self.common_variations[key][:3]:
                            matches.append({
                                'query': song,
                                'confidence': 0.85,
                                'type': 'phonetic_match',
                                'reason': f'Detected {sound} pattern'
                            })
        return matches
    
    def _analyze_pattern(self, text: str) -> List[Dict]:
        """Analyze repetitive patterns in the input"""
        matches = []
        
        # Detect repetitions like "nananana"
        patterns = re.findall(r'(\w{1,3})\1{2,}', text)
        for pattern in patterns:
            base = pattern[:2] if len(pattern) > 1 else pattern
            
            # Map to common song patterns
            if base in ['na', 'la', 'do', 'da', 'oh', 'he', 'ye', 'sh', 'bo', 'du']:
                key = base * 2
                if key in self.common_variations:
                    for song in self.common_variations[key][:3]:
                        matches.append({
                            'query': song,
                            'confidence': 0.9,
                            'type': 'pattern_analysis',
                            'reason': f'Repetitive {base} pattern detected'
                        })
        
        return matches
    
    def _fuzzy_match(self, text: str) -> List[Dict]:
        """Use fuzzy matching to find similar patterns"""
        matches = []
        
        for pattern_key, songs in self.common_variations.items():
            similarity = SequenceMatcher(None, text, pattern_key).ratio()
            if similarity > 0.6:
                for song in songs[:2]:
                    matches.append({
                        'query': song,
                        'confidence': similarity,
                        'type': 'fuzzy_match',
                        'reason': f'Similar to {pattern_key} pattern'
                    })
        
        return matches
    
    def _generate_search_queries(self, text: str) -> List[Dict]:
        """Generate intelligent search queries based on input"""
        queries = []
        
        # Clean and analyze the text
        cleaned = re.sub(r'[^\w\s]', ' ', text).strip()
        
        # Create variations
        variations = [
            f"{text} song",
            f"{text} lyrics",
            f"songs that go {text}",
            f"{text} music",
            f"{text} official"
        ]
        
        # If it's repetitive, add specific searches
        if len(set(text)) <= 3:  # Few unique characters = repetitive
            variations.extend([
                f"song with {text} in chorus",
                f"famous {text} song",
                f"{text} viral song",
                f"{text} tiktok song"
            ])
        
        for i, var in enumerate(variations[:5]):
            queries.append({
                'query': var,
                'confidence': 0.7 - (i * 0.1),
                'type': 'generated_query',
                'reason': 'AI-generated search term'
            })
        
        return queries
    
    def _intelligent_guess(self, text: str) -> List[Dict]:
        """Make intelligent guesses when no direct matches found"""
        guesses = []
        
        # Analyze text characteristics
        text_len = len(text)
        unique_chars = len(set(text))
        
        # Short repetitive text
        if text_len < 10 and unique_chars <= 3:
            guesses.extend([
                {'query': 'viral repetitive songs', 'confidence': 0.5, 'type': 'intelligent_guess'},
                {'query': 'songs with simple lyrics', 'confidence': 0.5, 'type': 'intelligent_guess'},
                {'query': f'{text} meme song', 'confidence': 0.6, 'type': 'intelligent_guess'}
            ])
        
        # Check for specific patterns
        if 'n' in text and 'a' in text:
            guesses.append({'query': 'songs with na na lyrics', 'confidence': 0.6, 'type': 'pattern_guess'})
        if 'l' in text and 'a' in text:
            guesses.append({'query': 'songs with la la lyrics', 'confidence': 0.6, 'type': 'pattern_guess'})
        if 'o' in text or 'oh' in text:
            guesses.append({'query': 'songs with oh oh lyrics', 'confidence': 0.6, 'type': 'pattern_guess'})
        
        # Add general search as fallback
        guesses.append({
            'query': f'{text}',
            'confidence': 0.4,
            'type': 'direct_search',
            'reason': 'Direct search fallback'
        })
        
        return guesses