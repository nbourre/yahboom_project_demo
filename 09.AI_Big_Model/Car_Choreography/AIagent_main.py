# Smart car main program entry - Chinese version

from Car_audio import * # Wake up and record audio
from Car_base_control import * # Basic actions
from Car_avoid_api import * # Obstacle avoidance actions
from Car_music_api import * # Online music player

from Car_speak_iat import * # Speech recognition
from Car_tts import Car_Xinghou_speaktts # Speech synthesis and playback

from Car_tongyi_speak_iat import rec_wav_music_Tongyi # Alibaba speech recognition
from Car_tongyi_tts import tonyi_tts # Alibaba speech synthesis

from Car_agent import * # Action orchestration agent
from Car_agent_Online import *

import os,sys,time,threading,requests
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)




response = ''
agent_plan_output = ''
xuanxin = 0 # Wake-up flag

def Speak_Vioce():
    global response
    if TTS_IAT_Tongyi:
        tonyi_tts(response)
    else:
        Car_Xinghou_speaktts(response)
    
    
# Agent thread
def Agent_Contorl():
    global agent_plan_output,xuanxin
    xuanxin = 0
    for each in agent_plan_output['function']: # Run each function planned by the agent
        if xuanxin == 1:
            return # Interrupt has already been triggered
        
        print('Starting action execution', each)
        try: 
            eval(each)
        except:
            continue
    

def play_agent():
    print("start")
    global response,agent_plan_output,xuanxin
    while True:
        if detect_keyword():
            # Interruption handling
            xuanxin = 1
            os.system("pkill mplayer") 
            Car_Reset() # Reset the car
            time.sleep(.2)
            
            # Delete the existing recording first
            if os.path.exists('./myrec.wav'):
                os.remove('./myrec.wav')
            time.sleep(0.2)

            start_recording()

            time.sleep(0.2)
            if TTS_IAT_Tongyi:
                rectext = rec_wav_music_Tongyi()# Run speech recognition
            else:
                rectext = rec_wav_music()# Run speech recognition
            
            #rectext = 'Stop when you encounter an object 15 cm ahead, then turn left half a circle'

            if rectext != "":
                print("Q:"+ rectext)
                try:
                    if AI_Agent:
                        agent_plan_output = eval(Car_tonyi_agent_online(rectext))# Online agent
                    else: 
                        agent_plan_output = eval(Car_Agent_Plan(rectext))# Calls the local agent
                        
                    
                    #print('Planned agent actions:\n', agent_plan_output)
                    response = agent_plan_output['response'] # Get what the robot wants to say
                    ###print('Start speech synthesis and playback: '+response)  
                except:
                    display_text = "Failed to retrieve action information, please try again..."
                    print(display_text)
                    continue
                
                print("A:"+response)


                # Start the speech thread so it can speak while moving
                tts_thread = threading.Thread(target=Speak_Vioce)
                tts_thread.daemon = True  
                tts_thread.start()
                
                # Start the action execution thread
                tts_thread = threading.Thread(target=Agent_Contorl)
                tts_thread.daemon = True  
                tts_thread.start()
                

            else :
                print("No information was recognized, please try again")
            if rectext == 0:
               break




if __name__ == '__main__':
    net = False
    try:
        html = requests.get("http://www.baidu.com", timeout=3)
        net = True
    except Exception as e:
        print(f"Network check failed: {e}")
        net = False
    if net:  
        Car_Reset() # Reset the car
        try:
            play_agent()
        except:
            Car_Reset() # Reset the car
    else:
        print("Please restart the program. If the problem persists, check whether the network configuration has Internet access.")
        while True:
            time.sleep(0.1)