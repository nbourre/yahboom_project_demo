import os,sys,time,threading,requests

from xinghou_speak_iat import rec_wav_music
from tonyi_video_api import *
from recode_video import *
from xinghou_tts import *

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from API_KEY import *
from audio import start_recording, detect_keyword
from tongyi_speak_iat import rec_wav_music_Tongyi #Alibaba speech recognition
from tongyi_tts import tonyi_tts #Alibaba speech synthesis

response = ''
def Speak_Vioce():
    global response
    if TTS_IAT_Tongyi:
        tonyi_tts(response)
    else:
        Xinghou_speaktts(response)# Play audio



#Test the network
net = False
try:
    html = requests.get("http://www.baidu.com", timeout=2)
    net = True
except Exception as e:
    print(f"Network check failed: {e}")
    net = False

# Record and control the robot
if net:
    while True:
        if detect_keyword():
            os.system("pkill mplayer") 
            time.sleep(.2)
            
            start_recording()
            time.sleep(1)
            
            
            if TTS_IAT_Tongyi:
                content = rec_wav_music_Tongyi()
            else:
                content = rec_wav_music()
                
            #content ='红色小球有没有被人拿走'
            if content != "":
                print("Q:"+content)
                
                record_video()# Record video
                
                re =Tongyi_video_api(content)

                print("A:"+re)
                try:
                    response = re
                    tts_thread = threading.Thread(target=Speak_Vioce)
                    tts_thread.daemon = True  
                    tts_thread.start()
                    
                except:
                    pass
                
                play_video()# Play the recorded video
            if content == 0:
               break
        time.sleep(0.1)  
else:
    print("Network is not connected. Please restart.")
    while True:
        time.sleep(0.1)

