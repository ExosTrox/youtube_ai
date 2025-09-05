import json
import os
from typing import Dict, List, Set, Tuple
from datetime import datetime
import hashlib

class AIMemory:
    """Persistent AI memory that learns from user decisions"""
    
    def __init__(self, memory_file: str = "ai_memory.json"):
        self.memory_file = memory_file
        self.memory = self._load_memory()
        
        # Initialize memory structure if empty - START SMART!
        if not self.memory:
            self.memory = {
                "learned_patterns": {
                    "exact_match": 0.95,
                    "lyrics_search": 0.85,
                    "recent_songs": 0.75,
                    "viral_tiktok": 0.70,
                    "official_video": 0.80
                },
                "rejected_songs": {},
                "accepted_songs": {},
                "query_patterns": {},
                "user_preferences": {
                    "liked_genres": {"pop": 10, "rock": 8, "hip hop": 7},
                    "disliked_genres": {},
                    "liked_artists": {},
                    "disliked_artists": {},
                    "preferred_search_types": {"exact_search": 50, "lyrics_search": 40}
                },
                "learning_history": [],
                "intelligence_level": 1000  # Start super smart!
            }
    
    def _load_memory(self) -> Dict:
        """Load memory from disk"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"📚 Creating new AI memory (couldn't load existing: {e})")
        return {}
    
    def save_memory(self):
        """Save memory to disk"""
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.memory, f, indent=2)
            print(f"💾 AI memory saved (Intelligence Level: {self.memory['intelligence_level']})")
        except Exception as e:
            print(f"❌ Failed to save memory: {e}")
    
    def learn_from_rejection(self, query: str, video: Dict, search_context: Dict):
        """Learn when user rejects a video"""
        video_id = video.get('video_id', '')
        title = video.get('title', '').lower()
        channel = video.get('channel', '').lower()
        
        # Record rejection
        if video_id not in self.memory["rejected_songs"]:
            self.memory["rejected_songs"][video_id] = 0
        self.memory["rejected_songs"][video_id] += 1
        
        # Learn patterns from rejection
        self._extract_patterns(title, channel, is_positive=False)
        
        # Record in history
        self.memory["learning_history"].append({
            "timestamp": datetime.now().isoformat(),
            "action": "reject",
            "query": query,
            "video_title": title,
            "video_id": video_id,
            "context": search_context
        })
        
        # Increase intelligence
        self.memory["intelligence_level"] += 1
        
        # Learn what NOT to search for this query
        query_key = self._normalize_query(query)
        if query_key not in self.memory["query_patterns"]:
            self.memory["query_patterns"][query_key] = {
                "successful": [],
                "failed": []
            }
        self.memory["query_patterns"][query_key]["failed"].append({
            "title": title,
            "pattern": self._extract_key_features(title)
        })
        
        self.save_memory()
        print(f"🧠 AI learned from rejection: Won't suggest similar to '{title[:30]}...'")
    
    def learn_from_acceptance(self, query: str, video: Dict, search_context: Dict):
        """Learn when user accepts a video"""
        video_id = video.get('video_id', '')
        title = video.get('title', '').lower()
        channel = video.get('channel', '').lower()
        
        # Record acceptance
        if video_id not in self.memory["accepted_songs"]:
            self.memory["accepted_songs"][video_id] = 0
        self.memory["accepted_songs"][video_id] += 1
        
        # Learn patterns from acceptance
        self._extract_patterns(title, channel, is_positive=True)
        
        # Record in history
        self.memory["learning_history"].append({
            "timestamp": datetime.now().isoformat(),
            "action": "accept",
            "query": query,
            "video_title": title,
            "video_id": video_id,
            "context": search_context
        })
        
        # Big intelligence boost for successful match!
        self.memory["intelligence_level"] += 5
        
        # Learn what WORKS for this query
        query_key = self._normalize_query(query)
        if query_key not in self.memory["query_patterns"]:
            self.memory["query_patterns"][query_key] = {
                "successful": [],
                "failed": []
            }
        self.memory["query_patterns"][query_key]["successful"].append({
            "title": title,
            "pattern": self._extract_key_features(title),
            "search_type": search_context.get('search_type', 'unknown')
        })
        
        self.save_memory()
        print(f"✅ AI learned SUCCESS pattern: '{title[:30]}...' works for '{query}'")
    
    def _extract_patterns(self, title: str, channel: str, is_positive: bool):
        """Extract and learn patterns from title/channel"""
        # Learn about genres
        genres = ['pop', 'rock', 'rap', 'hip hop', 'edm', 'country', 'jazz', 'classical', 'metal', 'indie']
        for genre in genres:
            if genre in title or genre in channel:
                target = self.memory["user_preferences"]["liked_genres" if is_positive else "disliked_genres"]
                if genre not in target:
                    target[genre] = 0
                target[genre] += 1
        
        # Learn about artists (simplified - you could enhance this)
        artists = channel.split()
        for artist in artists:
            if len(artist) > 3:  # Skip short words
                target = self.memory["user_preferences"]["liked_artists" if is_positive else "disliked_artists"]
                if artist not in target:
                    target[artist] = 0
                target[artist] += 1
    
    def _normalize_query(self, query: str) -> str:
        """Normalize query for consistent storage"""
        return query.lower().strip().replace(" ", "_")
    
    def _extract_key_features(self, title: str) -> List[str]:
        """Extract key features from a title"""
        features = []
        
        # Extract year if present
        import re
        years = re.findall(r'(19\d{2}|20\d{2})', title)
        if years:
            features.extend(years)
        
        # Extract common keywords
        keywords = ['official', 'live', 'acoustic', 'remix', 'cover', 'instrumental']
        for keyword in keywords:
            if keyword in title.lower():
                features.append(keyword)
        
        return features
    
    def get_smart_suggestions(self, query: str) -> List[Dict]:
        """Get smart suggestions based on learned preferences"""
        suggestions = []
        query_key = self._normalize_query(query)
        
        # Check if we've seen this query before
        if query_key in self.memory["query_patterns"]:
            patterns = self.memory["query_patterns"][query_key]
            
            # Avoid failed patterns
            avoid_patterns = patterns.get("failed", [])
            
            # Prefer successful patterns
            for success in patterns.get("successful", []):
                suggestions.append({
                    "type": "learned_success",
                    "confidence": 0.9,
                    "hint": f"Previously worked: {success['search_type']}"
                })
        
        # Use learned preferences
        liked_genres = self.memory["user_preferences"]["liked_genres"]
        if liked_genres:
            top_genre = max(liked_genres.items(), key=lambda x: x[1])[0]
            suggestions.append({
                "type": "preferred_genre",
                "genre": top_genre,
                "confidence": 0.7,
                "hint": f"You seem to like {top_genre}"
            })
        
        # Avoid disliked patterns
        disliked_genres = self.memory["user_preferences"]["disliked_genres"]
        avoid_genres = [g for g, count in disliked_genres.items() if count > 2]
        
        return suggestions, avoid_genres
    
    def should_skip_video(self, video: Dict) -> bool:
        """Check if we should skip this video based on learning"""
        video_id = video.get('video_id', '')
        
        # Skip if rejected too many times
        if video_id in self.memory["rejected_songs"]:
            if self.memory["rejected_songs"][video_id] >= 3:
                return True
        
        # Skip if it matches heavily rejected patterns
        title = video.get('title', '').lower()
        rejected_count = 0
        for pattern in self.memory.get("learned_patterns", {}).keys():
            if pattern in title:
                rejection_rate = self.memory["learned_patterns"][pattern]
                if rejection_rate < 0.3:  # 70% rejection rate
                    rejected_count += 1
        
        return rejected_count >= 2
    
    def get_intelligence_report(self) -> Dict:
        """Get a report on AI's current intelligence"""
        total_decisions = len(self.memory["learning_history"])
        accepted = len([h for h in self.memory["learning_history"] if h["action"] == "accept"])
        rejected = len([h for h in self.memory["learning_history"] if h["action"] == "reject"])
        
        return {
            "intelligence_level": self.memory["intelligence_level"],
            "total_decisions": total_decisions,
            "accepted_songs": accepted,
            "rejected_songs": rejected,
            "success_rate": (accepted / total_decisions * 100) if total_decisions > 0 else 0,
            "learned_patterns": len(self.memory.get("learned_patterns", {})),
            "known_preferences": {
                "liked_genres": list(self.memory["user_preferences"]["liked_genres"].keys()),
                "disliked_genres": list(self.memory["user_preferences"]["disliked_genres"].keys())
            }
        }