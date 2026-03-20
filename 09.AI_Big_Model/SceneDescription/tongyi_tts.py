import os,sys
import requests
import dashscope,time
from subprocess import Popen
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *


def tonyi_tts(strtts="How is the weather today?"):
    text = strtts
    response = dashscope.audio.qwen_tts.SpeechSynthesizer.call(
        model=TONYI_API_TTS_MODEL,
        api_key=TONYI_key,
        text=text,
        voice="Cherry",
    )
    audio_url = response.output.audio["url"]
    save_path = "answer.wav"  # Custom save path

    try:
        response = requests.get(audio_url)
        response.raise_for_status()  # Check whether the request succeeded
        with open(save_path, 'wb') as f:
            f.write(response.content)
        #print(f"Audio file saved to：{save_path}")
        
        # Play audio
        proc = Popen("mplayer ./answer.wav", shell=True)
        proc.wait()
        time.sleep(0.5)
    except Exception as e:
        print(f"tts fail：{str(e)}")
        
        