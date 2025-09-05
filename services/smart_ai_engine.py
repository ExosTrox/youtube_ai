from typing import List, Dict, Set, Tuple
import re
import random
from difflib import SequenceMatcher

class SmartAIEngine:
    def __init__(self):
        self.rejected_patterns = set()  # Track what user doesn't want
        self.search_history = []  # Track what we've already tried
        self.current_session_rejects = []  # Songs rejected this session
        
    def analyze_query(self, query: str, excluded_ids: List[str] = None) -> List[Dict]:
        """Truly intelligent query analysis"""
        query = query.lower().strip()
        excluded_ids = excluded_ids or []
        
        # Track rejections to learn what user DOESN'T want
        if excluded_ids:
            self.current_session_rejects.extend(excluded_ids)
            self._learn_from_rejections(query, excluded_ids)
        
        # Generate diverse search strategies
        strategies = self._generate_smart_strategies(query, len(excluded_ids))
        
        return strategies
    
    def _generate_smart_strategies(self, query: str, rejection_count: int) -> List[Dict]:
        """Generate increasingly diverse search strategies based on rejections"""
        strategies = []
        
        # Phase 1: Direct interpretation (only if no rejections)
        if rejection_count == 0:
            # Try the obvious matches first
            if 'na' in query or 'nana' in query:
                strategies.extend([
                    {'query': 'havana camila cabello', 'confidence': 0.9, 'type': 'direct_match'},
                    {'query': 'na na na my chemical romance', 'confidence': 0.8, 'type': 'direct_match'},
                    {'query': 'hey jude beatles na na', 'confidence': 0.7, 'type': 'direct_match'}
                ])
            if 'la' in query:
                strategies.extend([
                    {'query': 'shakira la la la', 'confidence': 0.8, 'type': 'direct_match'},
                    {'query': 'naughty boy la la la', 'confidence': 0.8, 'type': 'direct_match'}
                ])
        
        # Phase 2: Broaden search (1-2 rejections)
        elif rejection_count <= 2:
            # User rejected obvious matches, try related but different
            strategies.extend([
                {'query': f'{query} 2024 2023 new song', 'confidence': 0.7, 'type': 'recent_songs'},
                {'query': f'songs similar to {query}', 'confidence': 0.6, 'type': 'similar'},
                {'query': f'{query} remix cover version', 'confidence': 0.6, 'type': 'variations'},
                {'query': f'viral tiktok {query}', 'confidence': 0.5, 'type': 'trending'}
            ])
        
        # Phase 3: Different genres (3-4 rejections)
        elif rejection_count <= 4:
            # They don't want pop/mainstream, try other genres
            genres = ['rock', 'rap', 'edm', 'indie', 'jazz', 'classical', 'metal', 'country']
            random.shuffle(genres)  # Randomize to get variety
            for genre in genres[:4]:
                strategies.append({
                    'query': f'{genre} songs with {query}',
                    'confidence': 0.5,
                    'type': f'{genre}_genre'
                })
        
        # Phase 4: Completely different interpretation (5+ rejections)
        else:
            # User keeps rejecting - try COMPLETELY different approaches
            alternatives = self._generate_creative_alternatives(query)
            strategies.extend(alternatives)
            
            # Add some wildcard searches
            strategies.extend([
                {'query': 'most popular songs 2024', 'confidence': 0.3, 'type': 'popular_fallback'},
                {'query': 'viral songs right now', 'confidence': 0.3, 'type': 'trending_fallback'},
                {'query': f'songs you might not know {random.randint(2020, 2024)}', 'confidence': 0.2, 'type': 'discovery'}
            ])
        
        # Add rhythmic interpretation
        if self._is_rhythmic_pattern(query):
            strategies.extend(self._interpret_rhythm(query, rejection_count))
        
        # Ensure we don't repeat searches
        filtered_strategies = []
        for strategy in strategies:
            if strategy['query'] not in self.search_history:
                filtered_strategies.append(strategy)
                self.search_history.append(strategy['query'])
        
        # If we've exhausted options, generate random searches
        if len(filtered_strategies) < 3:
            filtered_strategies.extend(self._generate_random_searches(query))
        
        return filtered_strategies[:15]  # Return up to 15 strategies
    
    def _is_rhythmic_pattern(self, query: str) -> bool:
        """Check if query is a rhythmic pattern like 'na na na'"""
        # Remove spaces and check for repetition
        cleaned = re.sub(r'\s+', '', query)
        if len(set(cleaned)) <= 3:  # Very few unique characters
            return True
        # Check for repeated syllables
        patterns = re.findall(r'(\w{1,3})\1{2,}', query)
        return len(patterns) > 0
    
    def _interpret_rhythm(self, query: str, rejection_count: int) -> List[Dict]:
        """Interpret rhythmic patterns creatively"""
        strategies = []
        
        # Count the rhythm
        syllables = len(re.findall(r'(na|la|da|do|oh|ah|mm|ba|sha)', query))
        
        if syllables > 0:
            # Search by rhythm pattern
            strategies.extend([
                {'query': f'songs with {syllables} syllable hook', 'confidence': 0.4, 'type': 'rhythm_match'},
                {'query': f'catchy chorus {syllables} beats', 'confidence': 0.4, 'type': 'rhythm_pattern'},
                {'query': 'earworm songs cant get out of head', 'confidence': 0.3, 'type': 'catchy_songs'}
            ])
        
        # Try instrumental/no lyrics if many rejections
        if rejection_count > 3:
            strategies.extend([
                {'query': 'instrumental songs catchy beat', 'confidence': 0.3, 'type': 'instrumental'},
                {'query': 'songs without words but memorable', 'confidence': 0.3, 'type': 'instrumental'}
            ])
        
        return strategies
    
    def _generate_creative_alternatives(self, query: str) -> List[Dict]:
        """Generate creative alternative interpretations"""
        alternatives = []
        
        # Maybe they're looking for something completely different
        moods = ['happy', 'sad', 'energetic', 'chill', 'nostalgic', 'motivational']
        random.shuffle(moods)
        
        alternatives.extend([
            {'query': f'{moods[0]} songs for {moods[1]} mood', 'confidence': 0.3, 'type': 'mood_based'},
            {'query': f'underrated songs nobody knows', 'confidence': 0.3, 'type': 'hidden_gems'},
            {'query': f'one hit wonders forgotten songs', 'confidence': 0.3, 'type': 'forgotten'},
            {'query': f'meme songs funny viral', 'confidence': 0.2, 'type': 'meme_songs'}
        ])
        
        # Try different languages
        languages = ['spanish', 'korean', 'japanese', 'french', 'portuguese']
        random.shuffle(languages)
        alternatives.append({
            'query': f'{languages[0]} songs popular',
            'confidence': 0.2,
            'type': f'{languages[0]}_songs'
        })
        
        return alternatives
    
    def _generate_random_searches(self, query: str) -> List[Dict]:
        """Last resort: generate random but relevant searches"""
        random_searches = []
        
        # Random years
        year = random.randint(1970, 2024)
        random_searches.append({
            'query': f'best songs of {year}',
            'confidence': 0.1,
            'type': 'random_year'
        })
        
        # Random activities
        activities = ['workout', 'studying', 'driving', 'party', 'sleeping', 'cooking']
        activity = random.choice(activities)
        random_searches.append({
            'query': f'best songs for {activity}',
            'confidence': 0.1,
            'type': 'activity_based'
        })
        
        return random_searches
    
    def _learn_from_rejections(self, query: str, excluded_ids: List[str]):
        """Learn what the user doesn't want"""
        # Track patterns that were rejected
        if 'na' in query and len(excluded_ids) > 2:
            self.rejected_patterns.add('havana_style')
            self.rejected_patterns.add('na_na_songs')
        if 'la' in query and len(excluded_ids) > 2:
            self.rejected_patterns.add('la_la_songs')
    
    def reset_session(self):
        """Reset for new search session"""
        self.current_session_rejects = []
        self.search_history = []