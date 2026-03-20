# coding=utf-8
import os,sys
import requests
import dashscope,time
import subprocess
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *



def is_mplayer_playing():
    # Check whether the mplayer process exists
    try:
        # Use pgrep to search for mplayer processes
        result = subprocess.check_output(['pgrep', '-l', 'mplayer'])
        if not result:
            return False
        return True
    except subprocess.CalledProcessError:
        return False

   
def tonyi_tts(strtts="今天天气怎么样？"):
    text = strtts
    response = dashscope.audio.qwen_tts.SpeechSynthesizer.call(
        model=TONYI_API_TTS_MODEL,
        api_key=TONYI_key,
        text=text,
        voice="Cherry",
    )
    audio_url = response.output.audio["url"]
    save_path = "./Car_Choreography/answer.wav"  # Custom save path

    try:
        response = requests.get(audio_url)
        response.raise_for_status()  # Check whether the request succeeded
        with open(save_path, 'wb') as f:
            f.write(response.content)
        #print(f"Audio file saved to：{save_path}")
        
        while is_mplayer_playing():#Wait for playback to finish
            pass
        os.system('mplayer ./Car_Choreography/answer.wav < /dev/null > /dev/null 2>1 &')
        time.sleep(0.5)
        
        
    except Exception as e:
        print(f"tts fail：{str(e)}")
            
    
    