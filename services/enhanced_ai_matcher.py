from typing import List, Dict, Optional, Tuple
import re
from difflib import SequenceMatcher
import json

class EnhancedAIMatcher:
    def __init__(self):
        self.song_database = self._build_song_database()
        self.excluded_videos = set()  # Track deleted/wrong results
        
    def _build_song_database(self):
        """Enhanced database with real song lyrics patterns"""
        return {
            # Songs with "na na" sounds
            'havana': {
                'patterns': ['havana', 'na na', 'oh na na', 'half of my heart'],
                'artist': 'Camila Cabello',
                'keywords': ['havana', 'cuba', 'atlanta']
            },
            'hey_jude': {
                'patterns': ['hey jude', 'na na na', 'better better'],
                'artist': 'The Beatles',
                'keywords': ['jude', 'beatles']
            },
            'mcr_nanana': {
                'patterns': ['na na na', 'danger days', 'make some noise'],
                'artist': 'My Chemical Romance',
                'keywords': ['mcr', 'chemical romance', 'danger']
            },
            'whats_my_name': {
                'patterns': ['oh na na', 'whats my name', 'rihanna'],
                'artist': 'Rihanna ft. Drake',
                'keywords': ['rihanna', 'drake', 'name']
            },
            
            # Songs with "la la" sounds
            'lala_naughty': {
                'patterns': ['la la la', 'cant hear', 'covering my ears'],
                'artist': 'Naughty Boy ft. Sam Smith',
                'keywords': ['naughty boy', 'sam smith', 'lala']
            },
            'lala_shakira': {
                'patterns': ['la la la', 'brazil', 'world cup', 'dare'],
                'artist': 'Shakira',
                'keywords': ['shakira', 'brazil', '2014']
            },
            'cant_get_out': {
                'patterns': ['la la la', 'cant get you out', 'head'],
                'artist': 'Kylie Minogue',
                'keywords': ['kylie', 'cant get out']
            },
            
            # Songs with "oh" sounds
            'crazy_love': {
                'patterns': ['uh oh', 'crazy in love', 'got me looking'],
                'artist': 'Beyonce ft. Jay-Z',
                'keywords': ['beyonce', 'crazy', 'love']
            },
            'oh_my_god': {
                'patterns': ['oh my god', 'oh oh oh', 'usher'],
                'artist': 'Usher ft. will.i.am',
                'keywords': ['usher', 'omg']
            },
            
            # Songs with "doo" sounds
            'baby_shark': {
                'patterns': ['doo doo', 'baby shark', 'mommy shark'],
                'artist': 'Pinkfong',
                'keywords': ['shark', 'baby', 'pinkfong']
            },
            'de_do_do': {
                'patterns': ['de do do', 'de da da', 'police'],
                'artist': 'The Police',
                'keywords': ['police', 'sting']
            },
            
            # Additional popular songs
            'shape_of_you': {
                'patterns': ['shape of you', 'love your body', 'push pull'],
                'artist': 'Ed Sheeran',
                'keywords': ['ed sheeran', 'shape']
            },
            'despacito': {
                'patterns': ['despacito', 'puerto rico', 'pasito'],
                'artist': 'Luis Fonsi',
                'keywords': ['despacito', 'fonsi', 'daddy yankee']
            }
        }
    
    def search_with_ai(self, query: str, exclude_ids: List[str] = None) -> List[Dict]:
        """Enhanced AI search with exclusion support"""
        query = query.lower().strip()
        
        # Update excluded videos
        if exclude_ids:
            self.excluded_videos.update(exclude_ids)
        
        results = []
        
        # 1. Direct lyric matching with fuzzy logic
        lyric_matches = self._match_lyrics_fuzzy(query)
        results.extend(lyric_matches)
        
        # 2. Phonetic and sound pattern matching
        phonetic_matches = self._advanced_phonetic_match(query)
        results.extend(phonetic_matches)
        
        # 3. Keyword extraction and matching
        keyword_matches = self._keyword_extraction(query)
        results.extend(keyword_matches)
        
        # 4. Generate intelligent search queries
        generated = self._generate_smart_queries(query)
        results.extend(generated)
        
        # Filter out excluded videos
        filtered_results = []
        seen = set()
        
        for r in sorted(results, key=lambda x: x['confidence'], reverse=True):
            if r.get('video_id') not in self.excluded_videos and r['query'] not in seen:
                filtered_results.append(r)
                seen.add(r['query'])
        
        return filtered_results[:10]
    
    def _match_lyrics_fuzzy(self, query: str) -> List[Dict]:
        """Fuzzy matching for partial/incorrect lyrics"""
        matches = []
        query_words = query.split()
        
        for song_id, song_data in self.song_database.items():
            best_score = 0
            matched_pattern = None
            
            for pattern in song_data['patterns']:
                # Check exact substring match
                if pattern in query:
                    best_score = max(best_score, 0.95)
                    matched_pattern = pattern
                
                # Check word-by-word similarity
                pattern_words = pattern.split()
                for q_word in query_words:
                    for p_word in pattern_words:
                        similarity = SequenceMatcher(None, q_word, p_word).ratio()
                        if similarity > 0.7:
                            best_score = max(best_score, similarity)
                            matched_pattern = pattern
                
                # Check overall similarity
                overall_sim = SequenceMatcher(None, query, pattern).ratio()
                if overall_sim > 0.5:
                    best_score = max(best_score, overall_sim)
                    matched_pattern = pattern
            
            if best_score > 0.5:
                matches.append({
                    'query': f"{song_data['artist']} {matched_pattern}",
                    'confidence': best_score,
                    'type': 'fuzzy_lyric_match',
                    'reason': f"Matched '{matched_pattern}' with {int(best_score*100)}% confidence",
                    'song_id': song_id
                })
        
        return matches
    
    def _advanced_phonetic_match(self, query: str) -> List[Dict]:
        """Advanced phonetic matching for sound patterns"""
        matches = []
        
        # Detect repetitive patterns
        patterns = {
            r'n+a+': ['na', 'nana', 'havana'],
            r'l+a+': ['la', 'lala', 'lalala'],
            r'o+h*': ['oh', 'ooh', 'uh'],
            r'd+[ou]+': ['doo', 'do', 'du'],
            r'y+e+a*h*': ['yeah', 'ya', 'yea'],
            r'h+e+y+': ['hey', 'hay'],
            r'b+[ou]+m+': ['boom', 'bum'],
            r'm+': ['mmm', 'hmm']
        }
        
        for regex, keywords in patterns.items():
            if re.search(regex, query, re.IGNORECASE):
                for keyword in keywords:
                    # Find songs with this sound
                    for song_id, song_data in self.song_database.items():
                        for pattern in song_data['patterns']:
                            if keyword in pattern.lower():
                                matches.append({
                                    'query': f"{song_data['artist']} {pattern}",
                                    'confidence': 0.75,
                                    'type': 'phonetic_match',
                                    'reason': f"Phonetic pattern '{keyword}' detected",
                                    'song_id': song_id
                                })
                                break
        
        return matches
    
    def _keyword_extraction(self, query: str) -> List[Dict]:
        """Extract and match keywords intelligently"""
        matches = []
        query_words = set(query.lower().split())
        
        for song_id, song_data in self.song_database.items():
            keyword_score = 0
            matched_keywords = []
            
            for keyword in song_data['keywords']:
                keyword_parts = set(keyword.lower().split())
                common = query_words.intersection(keyword_parts)
                if common:
                    keyword_score += len(common) / len(keyword_parts)
                    matched_keywords.extend(common)
            
            if keyword_score > 0:
                matches.append({
                    'query': f"{song_data['artist']} {song_data['patterns'][0]}",
                    'confidence': min(keyword_score, 0.9),
                    'type': 'keyword_match',
                    'reason': f"Keywords matched: {', '.join(matched_keywords)}",
                    'song_id': song_id
                })
        
        return matches
    
    def _generate_smart_queries(self, query: str) -> List[Dict]:
        """Generate intelligent search queries"""
        queries = []
        
        # Clean the query
        cleaned = re.sub(r'[^\w\s]', ' ', query).strip()
        
        # Different search strategies
        strategies = [
            (f"{query} lyrics", 0.6, "Direct lyric search"),
            (f"song goes like {query}", 0.55, "Common search pattern"),
            (f"{query} official video", 0.5, "Official video search"),
            (f"how does {query} song go", 0.45, "Question format"),
            (f"{query} tiktok viral", 0.4, "Social media trend")
        ]
        
        # Add specific strategies for short/repetitive queries
        if len(set(query)) <= 4:  # Very repetitive
            strategies.extend([
                (f"repetitive {query} song", 0.65, "Repetitive pattern search"),
                (f"song with {query} chorus", 0.6, "Chorus search"),
                (f"{query} hook song", 0.55, "Hook search")
            ])
        
        for search_query, confidence, reason in strategies:
            queries.append({
                'query': search_query,
                'confidence': confidence,
                'type': 'generated_query',
                'reason': reason
            })
        
        return queries
    
    def reset_exclusions(self):
        """Reset the excluded videos list"""
        self.excluded_videos.clear()