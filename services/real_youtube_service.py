from typing import List, Dict, Optional
import re
import json
from yt_dlp import YoutubeDL
import hashlib

class RealYouTubeService:
    def __init__(self):
        self.ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
            'force_generic_extractor': False,
        }
        
    def search_youtube(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search YouTube using yt-dlp"""
        try:
            with YoutubeDL(self.ydl_opts) as ydl:
                # Search YouTube
                search_query = f"ytsearch{max_results}:{query}"
                search_results = ydl.extract_info(search_query, download=False)
                
                if not search_results or 'entries' not in search_results:
                    return []
                
                results = []
                for entry in search_results['entries']:
                    if entry:
                        video_id = entry.get('id', '')
                        title = entry.get('title', 'Unknown Title')
                        channel = entry.get('uploader', 'Unknown Channel')
                        duration = entry.get('duration', 0)
                        view_count = entry.get('view_count', 0)
                        
                        # Format duration safely
                        if isinstance(duration, (int, float)) and duration > 0:
                            mins = int(duration // 60)
                            secs = int(duration % 60)
                            duration_str = f"{mins}:{secs:02d}"
                        else:
                            duration_str = "Unknown"
                        
                        results.append({
                            'video_id': video_id,
                            'title': title,
                            'channel': channel,
                            'thumbnail': f'https://i.ytimg.com/vi/{video_id}/hqdefault.jpg',
                            'description': entry.get('description', '')[:200] if entry.get('description') else '',
                            'url': f'https://www.youtube.com/watch?v={video_id}',
                            'duration': duration_str,
                            'view_count': view_count if isinstance(view_count, int) else 0
                        })
                
                return results
                
        except Exception as e:
            print(f"Error searching YouTube with yt-dlp: {str(e)}")
            # Fallback to alternate search
            return self._fallback_search(query, max_results)
    
    def _fallback_search(self, query: str, max_results: int) -> List[Dict]:
        """Fallback search method using different approach"""
        try:
            # Try alternate search with modified query
            with YoutubeDL(self.ydl_opts) as ydl:
                # Try searching with "song" appended
                search_query = f"ytsearch{max_results}:{query} song"
                search_results = ydl.extract_info(search_query, download=False)
                
                if search_results and 'entries' in search_results:
                    results = []
                    for entry in search_results['entries']:
                        if entry:
                            video_id = entry.get('id', self._generate_id(entry.get('title', '')))
                            results.append({
                                'video_id': video_id,
                                'title': entry.get('title', f'Result for: {query}'),
                                'channel': entry.get('uploader', 'Music Channel'),
                                'thumbnail': f'https://i.ytimg.com/vi/{video_id}/hqdefault.jpg',
                                'description': f'Search result for {query}',
                                'url': f'https://www.youtube.com/watch?v={video_id}',
                                'duration': 'Unknown'
                            })
                    return results[:max_results]
                    
        except Exception as e:
            print(f"Fallback search also failed: {str(e)}")
        
        # Last resort - return search URL
        return [{
            'video_id': self._generate_id(query),
            'title': f'Search YouTube for: {query}',
            'channel': 'YouTube',
            'thumbnail': 'https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg',
            'description': f'Click to search YouTube for {query}',
            'url': f'https://www.youtube.com/results?search_query={query.replace(" ", "+")}',
            'duration': 'N/A'
        }]
    
    def _generate_id(self, text: str) -> str:
        """Generate a consistent ID from text"""
        return hashlib.md5(text.encode()).hexdigest()[:11]
    
    def search_by_lyrics(self, lyrics: str, max_results: int = 5) -> List[Dict]:
        """Search YouTube for songs by lyrics"""
        # Clean up the query
        search_query = f"{lyrics}"
        
        # Search YouTube
        results = self.search_youtube(search_query, max_results * 2)  # Get more to filter
        
        # Filter and rank results
        filtered = []
        for video in results:
            # Prioritize official videos, music videos, etc.
            title_lower = video['title'].lower()
            channel_lower = video['channel'].lower()
            
            # Score based on relevance
            score = 0
            if 'official' in title_lower: score += 3
            if 'music video' in title_lower or 'mv' in title_lower: score += 2
            if 'lyrics' in title_lower: score += 1
            if 'audio' in title_lower: score += 1
            if 'vevo' in channel_lower: score += 2
            
            video['relevance_score'] = score
            filtered.append(video)
        
        # Sort by relevance score
        filtered.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        # Remove relevance score before returning
        for video in filtered:
            video.pop('relevance_score', None)
        
        return filtered[:max_results]
    
    def get_video_details(self, video_id: str) -> Optional[Dict]:
        """Get details for a specific video"""
        try:
            with YoutubeDL(self.ydl_opts) as ydl:
                video_url = f'https://www.youtube.com/watch?v={video_id}'
                info = ydl.extract_info(video_url, download=False)
                
                if info:
                    return {
                        'video_id': video_id,
                        'title': info.get('title', 'Unknown'),
                        'channel': info.get('uploader', 'Unknown'),
                        'description': info.get('description', ''),
                        'thumbnail': f'https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg',
                        'duration': info.get('duration_string', 'Unknown'),
                        'view_count': info.get('view_count', 0),
                        'url': video_url
                    }
        except Exception as e:
            print(f"Error getting video details: {str(e)}")
        
        return None