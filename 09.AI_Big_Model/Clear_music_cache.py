import os

CACHE_FILE = "netease_music_cache.json"
MUSIC_CACHE_DIR = "music_cache"

def clear_cache():
    """Clear the cache."""
    try:
        # Clear search cache
        if os.path.exists(CACHE_FILE):
            os.remove(CACHE_FILE)
        
        # Clear music cache
        for file in os.listdir(MUSIC_CACHE_DIR):
            if file.endswith(".mp3"):
                os.remove(os.path.join(MUSIC_CACHE_DIR, file))
        
        print("Cache cleared!")
    except Exception as e:
        print(f"Error clearing cache: {str(e)}")
        

clear_cache()
