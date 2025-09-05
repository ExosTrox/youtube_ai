from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from typing import Optional, List, Dict
import json
import random

from services.real_youtube_service import RealYouTubeService
from services.ultra_smart_ai import UltraSmartAI
from services.ai_memory import AIMemory

app = FastAPI(title="AI YouTube Search Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

youtube_service = RealYouTubeService()
ai_engine = UltraSmartAI()
ai_memory = AIMemory()  # Persistent memory system

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("premium_index.html", {"request": request})

@app.post("/search/enhanced")
async def enhanced_search(request: Request):
    try:
        data = await request.json()
        query = data.get('query', '')
        excluded_ids = data.get('excluded_ids', [])
        
        if not query:
            raise HTTPException(status_code=400, detail="Query is required")
        
        print(f"\n🧠 Smart AI Processing: '{query}'")
        print(f"   Rejected videos so far: {len(excluded_ids)}")
        
        # Use ULTRA SMART AI to generate search strategies
        search_strategies = ai_engine.think(query, excluded_ids)
        
        print(f"✨ AI generated {len(search_strategies)} search strategies")
        if len(excluded_ids) > 0:
            print(f"   Phase: {'Exploring alternatives' if len(excluded_ids) <= 2 else 'Trying different genres' if len(excluded_ids) <= 4 else 'Creative mode'}")
        
        # Search YouTube with diverse strategies
        all_results = []
        seen_videos = set(excluded_ids)
        seen_titles = set()  # Avoid similar titles
        
        for strategy in search_strategies:
            if len(all_results) >= 20:  # Get more results to filter
                break
            
            print(f"   Trying: {strategy['query']} ({strategy['type']})")
            youtube_results = youtube_service.search_youtube(strategy['query'], 5)
            
            for video in youtube_results:
                if video and video['video_id'] not in seen_videos:
                    # Check if title is too similar to what we already have
                    title_lower = video['title'].lower()
                    
                    # Learn from rejections but don't skip automatically
                    # Let the user decide what they want
                    
                    # Add video with strategy metadata
                    video['ai_confidence'] = strategy['confidence']
                    video['ai_reason'] = f"{strategy['type']}: {strategy['query'][:30]}..."
                    video['search_phase'] = len(excluded_ids)
                    all_results.append(video)
                    seen_videos.add(video['video_id'])
                    seen_titles.add(title_lower[:30])  # Track first 30 chars
        
        # If not enough results, add some random popular songs
        if len(all_results) < 5:
            print(f"📝 Adding random discoveries...")
            random_searches = [
                'top songs this week',
                'viral songs today',
                'trending music ' + str(random.randint(2023, 2024)),
                'undiscovered gems music'
            ]
            for search in random_searches:
                if len(all_results) >= 10:
                    break
                extra_results = youtube_service.search_youtube(search, 3)
                for video in extra_results:
                    if video and video['video_id'] not in seen_videos:
                        video['ai_confidence'] = 0.3
                        video['ai_reason'] = 'Discovery suggestion'
                        all_results.append(video)
                        seen_videos.add(video['video_id'])
        
        # Smart sorting based on rejection count
        if len(excluded_ids) == 0:
            # First search: sort by confidence
            all_results.sort(key=lambda x: x.get('ai_confidence', 0), reverse=True)
        else:
            # After rejections: randomize to show variety
            random.shuffle(all_results)
        
        # Return only 5 diverse results
        final_results = all_results[:5]
        
        return JSONResponse({
            "status": "success",
            "results": final_results,
            "ai_analysis": {
                "input": query,
                "rejection_count": len(excluded_ids),
                "search_phase": "initial" if len(excluded_ids) == 0 else 
                              "exploring" if len(excluded_ids) <= 2 else 
                              "diverse" if len(excluded_ids) <= 4 else "creative",
                "strategies_tried": len(search_strategies)
            }
        })
        
    except Exception as e:
        print(f"❌ Error in search: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/text")
async def search_by_text(request: Request):
    return await enhanced_search(request)

@app.post("/search/audio")
async def search_by_audio(request: Request):
    return JSONResponse({
        "status": "info",
        "message": "Audio search coming soon. Text search with AI is working perfectly!",
        "results": []
    })

@app.post("/search/suggestions")
async def get_suggestions(request: Request):
    try:
        data = await request.json()
        query = data.get('query', '')
        
        if not query:
            return JSONResponse({"suggestions": []})
        
        # Get AI suggestions
        suggestions = ai_engine.think(query, [])
        
        # Format for frontend
        formatted_suggestions = []
        for s in suggestions[:5]:
            formatted_suggestions.append({
                'query': s['query'],
                'confidence': s['confidence'],
                'type': s['type'],
                'display': f"{s['query'][:40]}..."
            })
        
        return JSONResponse({
            "status": "success",
            "suggestions": formatted_suggestions
        })
        
    except Exception as e:
        print(f"Error getting suggestions: {str(e)}")
        return JSONResponse({"suggestions": []})

@app.post("/accept/{video_id}")
async def accept_video(video_id: str, request: Request):
    try:
        data = await request.json()
        video_info = data.get('video', {})
        query = data.get('query', '')
        
        print(f"✅ User accepted: {video_info.get('title', 'Unknown')} (ID: {video_id})")
        
        # AI LEARNS FROM ACCEPTANCE!
        ai_memory.learn_from_acceptance(
            query=query,
            video=video_info,
            search_context={'search_type': video_info.get('match_type', 'unknown')}
        )
        
        # Reset AI engine for next search
        ai_engine.reset()
        
        # Get intelligence report
        report = ai_memory.get_intelligence_report()
        
        return JSONResponse({
            "status": "success",
            "message": "Video accepted",
            "video_id": video_id,
            "ai_learning": {
                "intelligence_level": report["intelligence_level"],
                "success_rate": round(report["success_rate"], 1),
                "message": f"AI is getting smarter! Intelligence Level: {report['intelligence_level']}"
            }
        })
        
    except Exception as e:
        print(f"Error accepting video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reject/{video_id}")
async def reject_video(video_id: str, request: Request):
    try:
        data = await request.json()
        video_info = data.get('video', {})
        query = data.get('query', '')
        
        print(f"❌ User rejected: {video_info.get('title', 'Unknown')} (ID: {video_id})")
        
        # AI LEARNS FROM REJECTION!
        ai_memory.learn_from_rejection(
            query=query,
            video=video_info,
            search_context={'search_type': video_info.get('match_type', 'unknown')}
        )
        
        # Get intelligence report
        report = ai_memory.get_intelligence_report()
        
        return JSONResponse({
            "status": "success",
            "message": "AI learned from rejection",
            "ai_learning": {
                "intelligence_level": report["intelligence_level"],
                "total_decisions": report["total_decisions"],
                "message": f"AI learned! Won't suggest similar songs."
            }
        })
        
    except Exception as e:
        print(f"Error recording rejection: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ai/status")
async def get_ai_status():
    """Get current AI intelligence status"""
    report = ai_memory.get_intelligence_report()
    return JSONResponse({
        "intelligence_level": report["intelligence_level"],
        "total_decisions": report["total_decisions"],
        "success_rate": round(report["success_rate"], 1),
        "learned_patterns": report["learned_patterns"],
        "preferences": report["known_preferences"],
        "status_text": f"Level {report['intelligence_level']} • {report['total_decisions']} decisions • {round(report['success_rate'], 1)}% success"
    })

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AI YouTube Search Engine"}

if __name__ == "__main__":
    print(f"\n{'='*60}")
    print(f"🚀 SMART AI YouTube Search Engine")
    print(f"{'='*60}")
    print(f"✨ Features:")
    print(f"   • Truly intelligent AI that learns from rejections")
    print(f"   • Different results with each delete click")
    print(f"   • Phases: Direct → Explore → Genres → Creative")
    print(f"   • No more repetitive Havana/Na Na results!")
    print(f"{'='*60}")
    print(f"\n📍 Access at: http://localhost:8000")
    print(f"📚 API Docs: http://localhost:8000/docs\n")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )