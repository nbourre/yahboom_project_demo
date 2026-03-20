# Smart car main program entry

from Car_audio import * # Wake up and record audio
from Car_base_control import * # Basic actions
from Car_avoid_api import * # Obstacle avoidance actions
from Car_music_api import * # Online music player
from Car_agent_en import * # Action choreography agent

from car_speak_iat_en import rec_wav_music_en # Speech recognition
from car_tts_en import Xinghou_speaktts # Speech synthesis and playback

import os,sys,time,threading,requests
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)




response = ''
agent_plan_output = ''
xuanxin = 0 # Wake-up flag

def Speak_Vioce():
    global response
    Xinghou_speaktts(response)
    
    
# Agent thread
def Agent_Contorl():
    global agent_plan_output,xuanxin
    xuanxin = 0
    for each in agent_plan_output['function']: # Run each function planned by the agent
        if xuanxin == 1:
            return # Interrupt has already been triggered
        
        print('Start executing action', each)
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
            rectext = rec_wav_music_en()#Perform speech recognition
            
            if rectext != "":
                print("Q:"+ rectext)
                try:
                    agent_plan_output = eval(Car_Agent_Plan(rectext))
                    
                   
                    response = agent_plan_output['response'] # Get what the robot wants to say
                    
                except:
                    display_text = "Error in obtaining action information, please try again..."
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
        Car_Reset() 
        try:
            play_agent()
        except:
            Car_Reset() 
    else:
        print("Please restart the program. If the problem is not resolved, check if the network configuration can access the internet")
        while True:
            time.sleep(0.1)