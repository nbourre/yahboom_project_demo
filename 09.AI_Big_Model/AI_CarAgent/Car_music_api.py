import requests
import subprocess
import sys
import os
import time
import json
import threading
from datetime import datetime
import shutil
import re

# Global variables
CACHE_FILE = "netease_music_cache.json"
MUSIC_CACHE_DIR = "music_cache"
API_URL = "https://music.163.com/api/search/get/web"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Referer': 'https://music.163.com/'
}

# Create cache directory
if not os.path.exists(MUSIC_CACHE_DIR):
    os.makedirs(MUSIC_CACHE_DIR)

def load_cache():
    """Load cached data"""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_cache(cache):
    """Save cached data"""
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def search_music(query, limit=5):
    """
    Search NetEase Cloud Music.
    """
    cache = load_cache()
    cache_key = f"search_{query}"
    
    # Check cache
    if cache_key in cache:
        print("Using cached data")
        return cache[cache_key]
    
    params = {
        's': query,
        'type': 1,  # 1: single track
        'limit': limit,
        'offset': 0
    }
    
    try:
        response = requests.post(API_URL, headers=HEADERS, data=params)
        response.raise_for_status()
        data = response.json()
        
        if data['code'] == 200 and data['result']['songCount'] > 0:
            songs = []
            for song in data['result']['songs']:
                # Get artist names
                artists = [ar['name'] for ar in song['artists']]
                
                # Get album information
                album = song['album']['name']
                
                # Get song duration
                duration = time.strftime("%M:%S", time.gmtime(song['duration']/1000))
                
                # Get song ID
                song_id = song['id']
                
                songs.append({
                    'id': song_id,
                    'title': song['name'],
                    'artists': artists,
                    'album': album,
                    'duration': duration,
                    'search_query': query  # Save search keywords
                })
            
            # Save to cache
            cache[cache_key] = songs
            save_cache(cache)
            
            return songs
        else:
            print(f"No results found: {data.get('msg', 'unknown error')}")
            return []
            
    except Exception as e:
        print(f"Search error: {str(e)}")
        return []

def get_music_url(song_id):
    """
    Get music playback URL.
    """
    cache = load_cache()
    cache_key = f"url_{song_id}"
    
    # Check cache
    if cache_key in cache:
        return cache[cache_key]
    
    try: 
        # Use official API to obtain playback link
        api_url = f"https://music.163.com/song/media/outer/url?id={song_id}.mp3"
        
        # Save to cache
        cache[cache_key] = api_url
        save_cache(cache)
        
        return api_url
    
    except Exception as e:
        print(f"Error obtaining music URL: {str(e)}")
    
    return None

def download_music(song_id, url):
    """
    Download music to local cache.
    """
    cache_file = os.path.join(MUSIC_CACHE_DIR, f"{song_id}.mp3")
    
    if os.path.exists(cache_file) and os.path.getsize(cache_file) > 0:
        return cache_file
    
    try:
        response = requests.get(url, headers=HEADERS, stream=True)
        response.raise_for_status()
        
        with open(cache_file, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return cache_file
    except Exception as e:
        print(f"Error downloading music: {str(e)}")
        return None

def play_with_mplayer(file_path):
    """Play music using mplayer."""
    try:
        subprocess.run(['mplayer', '-really-quiet', file_path], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL,
                      check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def play_with_vlc(file_path):
    """Play music using VLC."""
    try:
        subprocess.run(['vlc', '--play-and-exit', '--quiet', file_path], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL,
                      check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def play_with_ffplay(file_path):
    """Play music using ffplay."""
    try:
        subprocess.run(['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', file_path], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL,
                      check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def play_with_mpv(file_path):
    """Play music using mpv."""
    try:
        subprocess.run(['mpv', '--really-quiet', file_path], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL,
                      check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def play_music(url, song_id):
    """
    Play music and automatically select an available player.
    """
    if not url:
        print("Error: No available playback URL")
        return False
        
    # Download music to local cache
    cache_file = download_music(song_id, url)
    
    if not cache_file or not os.path.exists(cache_file):
        print("Error: Unable to download music file")
        return False
    
    # Try different players
    players = [
        ("mplayer", play_with_mplayer),
        ("vlc", play_with_vlc),
        ("ffplay", play_with_ffplay),
        ("mpv", play_with_mpv)
    ]
    
    player_found = False
    for player_name, player_func in players:
        try:
            if player_func(cache_file):
                player_found = True
                break
        except:
            continue
    
    return player_found

def play_song_directly(query):
    """
    Play a song directly: search and play the first match.
    """
    print(f"\nSearch and play: {query}...")
    results = search_music(query, limit=1)
    
    if not results:
        print("No matching song found")
        return False
    
    song = results[0]
    artists = ", ".join(song['artists'])
    print(f"Song found: {artists} - {song['title']}")
    
    music_url = get_music_url(song['id'])
    if not music_url:
        print("Unable to obtain playback link, please try another song")
        return False
    
    print("Prepare to play music...")
    


    success = play_music(music_url, song['id'])
    if success:
        print("\nPlayback completed!")
    else:
        print("\nPlayback failed. Check whether a player is installed or if playback was interrupted.")
            
    return True


# def clear_cache():
#     """Clear cache"""
#     try:
#         # Clear search cache
#         if os.path.exists(CACHE_FILE):
#             os.remove(CACHE_FILE)
        
#         # Clear music cache
#         for file in os.listdir(MUSIC_CACHE_DIR):
#             if file.endswith(".mp3"):
#                 os.remove(os.path.join(MUSIC_CACHE_DIR, file))
        
#         print("Cache cleared!")
#     except Exception as e:
#         print(f"Error clearing cache: {str(e)}")

   
def is_mplayer_playing():
    # Check whether the mplayer process exists Check if the mplayer process exists
    try:
        # Use pgrep to search for mplayer processes Using pgrep to search for mplayer processes
        result = subprocess.check_output(['pgrep', '-l', 'mplayer'])
        if not result:
            return False
        return True
    except subprocess.CalledProcessError:
        return False
    

def Car_Music_API(strname='Meng Ran',strmusic='Shao Nian'):
    time.sleep(1.5)
    while is_mplayer_playing():  #Wait for the current audio playback to finish Wait for the audio playback to complete before playing again
            pass
           
    user_input = strname + ' '+ strmusic
    print(user_input)
        
    # Default mode: directly play "Singer Song Name"
    play_song_directly(user_input)

