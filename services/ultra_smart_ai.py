import random
import re
from typing import List, Dict

class UltraSmartAI:
    def __init__(self):
        self.reset()
        self.music_knowledge = self._load_music_knowledge()
        
    def _load_music_knowledge(self):
        """Pre-trained music knowledge base"""
        return {
            'spanish_hits': [
                'reggaeton', 'bad bunny', 'daddy yankee', 'j balvin', 'karol g', 'anuel aa',
                'ozuna', 'maluma', 'rauw alejandro', 'myke towers', 'farruko', 'nicky jam',
                'wisin y yandel', 'don omar', 'shakira', 'enrique iglesias', 'luis fonsi',
                'sebastian yatra', 'camilo', 'carlos vives', 'marc anthony', 'romeo santos',
                'prince royce', 'bachata', 'salsa', 'merengue', 'cumbia', 'vallenato',
                'regueton viejo', 'perreo', 'dembow', 'trap latino', 'musica latina',
                'rosalia', 'c tangana', 'natti natasha', 'becky g', 'anitta', 'pedro capo',
                'mau y ricky', 'cnco', 'reik', 'jesse y joy', 'mana', 'alejandro sanz',
                'ricardo arjona', 'juan luis guerra', 'vicente fernandez', 'banda', 'corridos',
                'christian nodal', 'grupo firme', 'calibre 50', 'banda ms', 'julion alvarez',
                'marco antonio solis', 'joan sebastian', 'pedro infante', 'selena'
            ],
            'english_hits': [
                'pop hits', 'taylor swift', 'ed sheeran', 'bruno mars', 'ariana grande',
                'the weeknd', 'dua lipa', 'billie eilish', 'olivia rodrigo', 'doja cat',
                'drake', 'post malone', 'justin bieber', 'shawn mendes', 'charlie puth',
                'harry styles', 'lizzo', 'sza', 'lana del rey', 'halsey', 'camila cabello',
                'travis scott', 'kanye west', 'kendrick lamar', 'j cole', 'lil baby',
                'gunna', '21 savage', 'migos', 'cardi b', 'megan thee stallion', 'nicki minaj',
                'beyonce', 'rihanna', 'frank ocean', 'tyler the creator', 'childish gambino',
                'imagine dragons', 'maroon 5', 'coldplay', 'onerepublic', 'panic at the disco',
                'twenty one pilots', 'fall out boy', 'paramore', 'green day', 'linkin park',
                'metallica', 'ac dc', 'guns n roses', 'nirvana', 'foo fighters',
                'red hot chili peppers', 'arctic monkeys', 'the killers', 'oasis', 'radiohead',
                'the beatles', 'queen', 'michael jackson', 'prince', 'david bowie'
            ],
            'genres': [
                'pop', 'rock', 'hip hop', 'rap', 'r&b', 'country', 'electronic', 'edm',
                'house', 'techno', 'dubstep', 'trap', 'reggae', 'jazz', 'blues', 'soul',
                'funk', 'disco', 'punk', 'metal', 'alternative', 'indie', 'folk', 'acoustic',
                'classical', 'opera', 'kpop', 'jpop', 'anime', 'lofi', 'chill', 'ambient'
            ],
            'lyric_patterns': {
                'nanana': ['hey jude beatles', 'na na na my chemical romance', 'havana camila cabello', 
                          'hey ya outkast', 'land of 1000 dances', 'gettin jiggy with it will smith',
                          'all the small things blink 182', 'batman theme', 'centerfold'],
                'lalala': ['la la la naughty boy', 'cant hear you lalala', 'shakira la la la',
                          'la la land soundtrack', 'deck the halls', 'kylie minogue cant get you',
                          'ashlee simpson lala', 'bbno$ lalala'],
                'yeah': ['yeah usher', 'yeah yeah yeahs', 'she loves you beatles', 'yeah 3x chris brown'],
                'ohoh': ['oh no marina', 'uh oh beyonce', 'oh oh oh usher', 'pompeii bastille'],
                'baby': ['baby justin bieber', 'baby shark', 'always be my baby mariah carey',
                        'baby one more time britney spears', 'baby got back', 'ice ice baby'],
                'love': ['love story taylor swift', 'crazy in love beyonce', 'love yourself justin bieber',
                        'i want it that way backstreet boys', 'love the way you lie eminem'],
                'dance': ['dance monkey', 'shut up and dance', 'i wanna dance with somebody',
                         'just dance lady gaga', 'safety dance', 'dance dance fall out boy'],
                'party': ['party rock anthem', 'party in the usa', 'fight for your right beastie boys',
                         'get the party started pink', 'party up dmx'],
                'tonight': ['tonight tonight hot chelle rae', 'give me everything pitbull', 
                           'we are young fun', 'tonight im loving you enrique'],
                'fire': ['we didnt start the fire', 'this girl is on fire', 'fire burning',
                        'firework katy perry', 'set fire to the rain adele'],
                'girl': ['girls just wanna have fun', 'rich girl', 'hollaback girl',
                        'material girl madonna', 'my girl temptations', 'jessies girl'],
                'boy': ['boys of summer', 'bad boy', 'pretty boy', 'boyfriend justin bieber',
                       'thats what makes you beautiful one direction'],
                'night': ['night moves', 'because the night', 'one more night maroon 5',
                         'all night long lionel richie', 'in the night the weeknd'],
                'time': ['time of your life green day', 'closing time', 'time after time',
                        'summertime sadness', 'sign of the times harry styles'],
                'world': ['we are the world', 'wonderful world', 'on top of the world',
                         'around the world daft punk', 'mad world'],
                'heart': ['heart attack demi lovato', 'jar of hearts', 'heartless kanye',
                         'dont go breaking my heart', 'total eclipse of the heart'],
                'dream': ['sweet dreams eurythmics', 'dream on aerosmith', 'wildest dreams taylor swift',
                         'lucid dreams juice wrld', 'boulevard of broken dreams'],
                'life': ['its my life bon jovi', 'life is a highway', 'good life onerepublic',
                        'thug life', 'vida loca ricky martin'],
                'come': ['come together beatles', 'come and get it selena gomez', 
                        'come as you are nirvana', 'come on eileen'],
                'go': ['let it go frozen', 'here i go again', 'go your own way fleetwood mac',
                      'wake me up before you go go'],
                'way': ['i want it that way', 'thats the way it is', 'my way frank sinatra',
                       'one way or another'],
                'day': ['good day sunshine beatles', 'beautiful day u2', 'new day',
                       'perfect day lou reed'],
                'feel': ['i feel good james brown', 'feel it still', 'hooked on a feeling',
                        'cant stop the feeling justin timberlake'],
                'know': ['you know my name', 'somebody that i used to know', 
                        'i know what you did last summer'],
                'want': ['i want you back jackson 5', 'want to want me', 'i really want you'],
                'need': ['need you now', 'all i need', 'need somebody'],
                'like': ['moves like jagger', 'smells like teen spirit', 'like a virgin madonna'],
                'one': ['one love bob marley', 'the one backstreet boys', 'one more time daft punk'],
                'two': ['two princes', 'takes two', 'two hearts'],
                'run': ['run the world beyonce', 'born to run', 'runaway kanye'],
                'walk': ['walk this way', 'walking on sunshine', 'walk the line'],
                'talk': ['talk dirty jason derulo', 'pillow talk zayn', 'smooth talk'],
                'look': ['look what you made me do', 'dont look back in anger', 'the look roxette'],
                'see': ['i can see clearly now', 'see you again wiz khalifa', 'cant see me'],
                'hear': ['hear me now', 'cant hear you', 'do you hear what i hear'],
                'make': ['make it rain', 'make me', 'make you feel my love'],
                'take': ['take on me', 'take me home country roads', 'take me to church'],
                'give': ['never gonna give you up', 'give me one reason', 'give it away'],
                'get': ['get lucky daft punk', 'lets get it on', 'get back beatles'],
                'all': ['all of me john legend', 'all star smash mouth', 'all the things she said'],
                'just': ['just the way you are', 'just cant get enough', 'just dance'],
                'now': ['right now', 'apocalypse now', 'not now'],
                'here': ['here comes the sun', 'wish you were here', 'from here to eternity'],
                'there': ['somewhere out there', 'is there something i should know', 'over there'],
                'when': ['when i was your man', 'when doves cry', 'when you believe'],
                'where': ['where is the love', 'where the wild things are', 'where have you been'],
                'what': ['what a wonderful world', 'what makes you beautiful', 'what is love'],
                'who': ['who let the dogs out', 'who are you', 'doctor who theme'],
                'why': ['tell me why', 'why dont we', 'this is why'],
                'how': ['how deep is your love', 'how to save a life', 'how you remind me']
            },
            'spanish_patterns': {
                'despacito': ['luis fonsi', 'daddy yankee', 'justin bieber remix'],
                'gasolina': ['daddy yankee', 'reggaeton clasico'],
                'baila': ['baila baila bad bunny', 'baila morena', 'baila esta cumbia'],
                'corazon': ['corazon sin cara', 'mi corazon', 'corazon espinado'],
                'amor': ['amor a primera vista', 'como la flor', 'amor prohibido'],
                'vida': ['vivir mi vida', 'la vida es una', 'pura vida'],
                'noche': ['la noche de anoche', 'esta noche', 'toda la noche'],
                'dia': ['un dia one day', 'buenos dias', 'dia de enero'],
                'quiero': ['yo quiero', 'te quiero', 'si quiero'],
                'tengo': ['tengo ganas', 'no tengo dinero', 'lo que tengo'],
                'vamos': ['vamos a la playa', 'vamonos', 'vamos pa la calle'],
                'dame': ['dame tu cosita', 'dame mas', 'dame amor'],
                'todo': ['todo de ti', 'todo cambio', 'con todo'],
                'nada': ['no es nada', 'de nada', 'nada de nada'],
                'siempre': ['para siempre', 'siempre brilla', 'siempre tu'],
                'nunca': ['nunca es suficiente', 'nunca me olvides', 'nunca volvere'],
                'ahora': ['ahora dice', 'ahora resulta', 'hasta ahora'],
                'solo': ['solamente tu', 'solo tu', 'yo solo'],
                'contigo': ['loco contigo', 'bailando contigo', 'quedate conmigo'],
                'sin': ['sin ti', 'sin pijama', 'sin miedo'],
                'mas': ['mas que nada', 'nada mas', 'mas y mas'],
                'mejor': ['es mejor', 'mejor asi', 'lo mejor'],
                'bien': ['esta bien', 'me siento bien', 'todo bien'],
                'mal': ['no esta mal', 'mal de amores', 'portarse mal'],
                'mujer': ['mujer latina', 'ella es mi mujer', 'mujer divina'],
                'hombre': ['hombre de negro', 'soy hombre', 'hombre lobo'],
                'chica': ['esa chica', 'chica ideal', 'chica loca'],
                'chico': ['chico malo', 'ese chico', 'chico del apartamento'],
                'fiesta': ['la fiesta', 'fiesta en la playa', 'vamos de fiesta'],
                'bailar': ['a bailar', 'quiero bailar', 'voy a bailar'],
                'cantar': ['canta conmigo', 'quiero cantar', 'cantare'],
                'llorar': ['no llores', 'me hace llorar', 'llorar por ti'],
                'reir': ['reir y llorar', 'hagamos reir', 'me hace reir'],
                'sonar': ['sonar contigo', 'a sonar', 'hacerlo sonar'],
                'pensar': ['pensar en ti', 'sin pensar', 'que pensar'],
                'sentir': ['sentir tu amor', 'puedo sentir', 'sin sentir'],
                'vivir': ['vivir sin ti', 'quiero vivir', 'volver a vivir'],
                'morir': ['morir de amor', 'antes de morir', 'no quiero morir'],
                'dormir': ['no puedo dormir', 'hora de dormir', 'dormir contigo'],
                'despertar': ['al despertar', 'despertar sin ti', 'quiero despertar']
            },
            'mood_based': {
                'happy': ['happy pharrell', 'good vibrations', 'walking on sunshine', 'dont worry be happy'],
                'sad': ['someone like you adele', 'hurt johnny cash', 'mad world', 'everybody hurts'],
                'party': ['party rock anthem', 'get the party started', 'party all the time'],
                'chill': ['lofi hip hop', 'chill vibes', 'relaxing music', 'meditation sounds'],
                'workout': ['eye of the tiger', 'pump it up', 'stronger kanye', 'till i collapse'],
                'romantic': ['thinking out loud', 'perfect ed sheeran', 'marry you bruno mars'],
                'nostalgic': ['80s hits', '90s throwback', '2000s playlist', 'classic rock'],
                'energetic': ['thunder imagine dragons', 'radioactive', 'pumped up kicks'],
                'melancholic': ['skinny love', 'the night we met', 'someone you loved'],
                'uplifting': ['dont stop believin', 'eye of the tiger', 'we are the champions']
            }
        }
        
    def reset(self):
        self.attempt = 0
        self.previous_strategies = []
        
    def think(self, query: str, excluded_ids: List[str]) -> List[Dict]:
        """
        Generate intelligent search strategies based on query and exclusions
        """
        query_lower = query.lower().strip()
        strategies = []
        self.attempt = len(excluded_ids)
        
        # Phase 1: ALWAYS search exactly what user typed first
        if len(excluded_ids) == 0:
            strategies.append({
                'query': query,
                'confidence': 1.0,
                'type': 'exact_search',
                'reason': 'Searching exactly what you typed'
            })
            
            # Also try with "lyrics" added for better results
            strategies.append({
                'query': f"{query} lyrics",
                'confidence': 0.9,
                'type': 'lyric_search',
                'reason': 'Searching as lyrics'
            })
            
            # Check if it matches known patterns
            for pattern, songs in self.music_knowledge['lyric_patterns'].items():
                if pattern in query_lower:
                    for song in songs[:2]:  # Top 2 matches
                        strategies.append({
                            'query': song,
                            'confidence': 0.8,
                            'type': 'pattern_match',
                            'reason': f'Common {pattern} song'
                        })
                        
            # Spanish pattern matching
            for pattern, songs in self.music_knowledge['spanish_patterns'].items():
                if pattern in query_lower:
                    for song in songs[:2]:
                        strategies.append({
                            'query': song,
                            'confidence': 0.8,
                            'type': 'spanish_match',
                            'reason': f'Spanish song with {pattern}'
                        })
                        
        # Phase 2: After first rejection, try variations
        elif len(excluded_ids) <= 2:
            # Try adding "song" or "music"
            strategies.append({
                'query': f"{query} song",
                'confidence': 0.8,
                'type': 'song_search',
                'reason': 'Looking for songs'
            })
            
            strategies.append({
                'query': f"{query} official video",
                'confidence': 0.7,
                'type': 'video_search', 
                'reason': 'Official videos'
            })
            
            # Try Spanish music if query might be Spanish
            spanish_words = ['la', 'el', 'que', 'de', 'en', 'y', 'a', 'por', 'con', 'para',
                           'es', 'un', 'una', 'mi', 'tu', 'su', 'te', 'me', 'se', 'lo']
            if any(word in query_lower.split() for word in spanish_words):
                strategies.append({
                    'query': f"{query} musica",
                    'confidence': 0.7,
                    'type': 'spanish_search',
                    'reason': 'Spanish music'
                })
                strategies.append({
                    'query': f"{query} reggaeton",
                    'confidence': 0.6,
                    'type': 'genre_search',
                    'reason': 'Reggaeton style'
                })
                
            # Try different years
            strategies.append({
                'query': f"{query} 2024",
                'confidence': 0.6,
                'type': 'recent_search',
                'reason': 'Recent versions'
            })
            
            strategies.append({
                'query': f"{query} 2023",
                'confidence': 0.6,
                'type': 'recent_search',
                'reason': 'Last year hits'
            })
            
        # Phase 3: Explore genres
        elif len(excluded_ids) <= 4:
            # Try different genres
            genres = ['pop', 'rock', 'hip hop', 'edm', 'reggaeton', 'r&b', 'indie']
            for genre in random.sample(genres, 3):
                strategies.append({
                    'query': f"{query} {genre}",
                    'confidence': 0.6,
                    'type': 'genre_exploration',
                    'reason': f'{genre.title()} version'
                })
                
            # Try remixes and covers
            strategies.append({
                'query': f"{query} remix",
                'confidence': 0.5,
                'type': 'remix_search',
                'reason': 'Remixed versions'
            })
            
            strategies.append({
                'query': f"{query} cover",
                'confidence': 0.5,
                'type': 'cover_search',
                'reason': 'Cover versions'
            })
            
            # Try Spanish/English artists
            if random.random() > 0.5:
                spanish_artist = random.choice(self.music_knowledge['spanish_hits'])
                strategies.append({
                    'query': f"{spanish_artist} {query}",
                    'confidence': 0.5,
                    'type': 'artist_search',
                    'reason': f'{spanish_artist} style'
                })
            else:
                english_artist = random.choice(self.music_knowledge['english_hits'])
                strategies.append({
                    'query': f"{english_artist} {query}",
                    'confidence': 0.5,
                    'type': 'artist_search',
                    'reason': f'{english_artist} style'
                })
                
        # Phase 4: Creative exploration
        elif len(excluded_ids) <= 6:
            # Extract key words
            words = query_lower.split()
            if words:
                # Search for similar sounding songs
                key_word = max(words, key=len)  # Longest word
                strategies.append({
                    'query': f"songs like {key_word}",
                    'confidence': 0.4,
                    'type': 'similar_search',
                    'reason': 'Similar songs'
                })
                
                # Try acoustic/piano versions
                strategies.append({
                    'query': f"{query} acoustic",
                    'confidence': 0.4,
                    'type': 'acoustic_search',
                    'reason': 'Acoustic version'
                })
                
                # Try live versions
                strategies.append({
                    'query': f"{query} live",
                    'confidence': 0.4,
                    'type': 'live_search',
                    'reason': 'Live performance'
                })
                
            # Try by mood
            moods = list(self.music_knowledge['mood_based'].keys())
            selected_mood = random.choice(moods)
            mood_songs = self.music_knowledge['mood_based'][selected_mood]
            strategies.append({
                'query': random.choice(mood_songs),
                'confidence': 0.3,
                'type': 'mood_search',
                'reason': f'{selected_mood.title()} vibes'
            })
            
        # Phase 5: Maximum creativity
        else:
            # Try TikTok/Viral
            strategies.append({
                'query': f"{query} tiktok",
                'confidence': 0.3,
                'type': 'viral_search',
                'reason': 'TikTok trending'
            })
            
            strategies.append({
                'query': f"{query} viral song",
                'confidence': 0.3,
                'type': 'viral_search',
                'reason': 'Viral hits'
            })
            
            # Try mashups
            strategies.append({
                'query': f"{query} mashup",
                'confidence': 0.3,
                'type': 'mashup_search',
                'reason': 'Mashup versions'
            })
            
            # Try completely different interpretations
            if 'na' in query_lower or 'la' in query_lower:
                strategies.append({
                    'query': "songs with repetitive lyrics",
                    'confidence': 0.2,
                    'type': 'pattern_search',
                    'reason': 'Similar patterns'
                })
                
            # Random popular songs from different cultures
            random_searches = [
                "kpop hits 2024",
                "bollywood songs",
                "arabic music trending",
                "brazilian funk",
                "afrobeat 2024",
                "french music hits",
                "italian songs popular"
            ]
            
            selected = random.choice(random_searches)
            strategies.append({
                'query': selected,
                'confidence': 0.2,
                'type': 'cultural_search',
                'reason': 'International hits'
            })
            
            # Ultimate random from knowledge base
            if random.random() > 0.5:
                random_spanish = random.choice(self.music_knowledge['spanish_hits'])
                strategies.append({
                    'query': random_spanish,
                    'confidence': 0.2,
                    'type': 'discovery_spanish',
                    'reason': 'Spanish discovery'
                })
            else:
                random_english = random.choice(self.music_knowledge['english_hits'])
                strategies.append({
                    'query': random_english,
                    'confidence': 0.2,
                    'type': 'discovery_english',
                    'reason': 'English discovery'
                })
                
        # Remove duplicates and limit
        seen_queries = set()
        unique_strategies = []
        for s in strategies:
            if s['query'].lower() not in seen_queries:
                unique_strategies.append(s)
                seen_queries.add(s['query'].lower())
                
        return unique_strategies[:8]  # Return top 8 strategies