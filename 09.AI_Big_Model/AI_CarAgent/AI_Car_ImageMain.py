# Main entry point

from Car_audio import * # Wake up and record audio

from Car_speak_iat import * # Speech recognition
from Car_tts import Car_Xinghou_speaktts # Speech synthesis and playback

from Car_tongyi_speak_iat import rec_wav_music_Tongyi # Alibaba speech recognition
from Car_tongyi_tts import tonyi_tts # Alibaba speech synthesis

from Car_decision_agent import * # Decision-layer agent
from Car_execute_api import Car_decison_action # Execute functions from execution-layer agent
from Car_base_control import Car_Reset,xuanxin,Get_Fail_Falg

import os,sys,time,threading,requests
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

import subprocess

# Kill process after interruption
def PIDkill_process(KillPath):
        try:
            # Use pgrep to find matching script processes
            result = subprocess.run(['pgrep', '-f', KillPath], capture_output=True, text=True, check=True)
            pids = result.stdout.strip().split('\n')
            # Iterate through all matched PIDs
            for pid in pids:
                try:
                    # Terminate process
                    subprocess.run(['kill', pid], check=True)
                    print(f"Process {pid} has been terminated.")
                except subprocess.CalledProcessError:
                    print(f"Failed to terminate process {pid}.")
        except subprocess.CalledProcessError:
            pass
            #print("No matching processes found.")


response = ''
agent_plan_output = ''


def Speak_Vioce():
    global response
    if TTS_IAT_Tongyi:
        tonyi_tts(response)
    else:
        Car_Xinghou_speaktts(response)
    
    
# Agent execution thread
def Agent_Contorl():
    global agent_plan_output,xuanxin
    xuanxin = 0
    for each in agent_plan_output['function']: # Run each planned function from the agent
        if xuanxin == 1:
            return # Interrupt has already been triggered
        
        try: 
            if Get_Fail_Falg() == 2:# Predicted failure action
                time.sleep(2)
                if TTS_IAT_Tongyi:
                    tonyi_tts('Unable to complete the task steps. Ending early.')
                else:
                    Car_Xinghou_speaktts('Unable to complete the task steps. Ending early.')
                break # End the task early
            
            
            print('Starting action execution', each)
            result = eval(each)
            
            if result == 1:
                result = eval(each)
                if result == 2:
                    break # End the task early
        except:
            continue
    

def play_agent_image():
    print("start")
    global response,agent_plan_output,xuanxin
    while True:
        if detect_keyword():
            # Interruption handling
            xuanxin = 1
            os.system("pkill mplayer") 
            PIDkill_process('./AI_CarAgent/Track_color_Follow_api.py')
            PIDkill_process('./AI_CarAgent/Track_color_line_api.py')
            PIDkill_process('./AI_CarAgent/Track_Face_Follow_api.py')
            PIDkill_process('./AI_CarAgent/Track_Food_api.py')
            Car_Reset() # Reset the car
            time.sleep(.2)
            os.system('mplayer ./ihere.wav < /dev/null > /dev/null 2>1 &') # Play "I am here"
            time.sleep(0.5)
            
            
            # Remove existing recording first
            if os.path.exists(SAVE_FILE):
                os.remove(SAVE_FILE)
            time.sleep(0.2)

            start_recording()

            time.sleep(0.2)
            if TTS_IAT_Tongyi:
                rectext = rec_wav_music_Tongyi()# Run speech recognition
            else:
                rectext = rec_wav_music()# Run speech recognition
            
            #rectext = 'Set the lights to yellow, rest 1s and nod, rest 1s and shake head, rest 1s and shake head, rest 1s and nod, tell me the distance to the obstacle ahead, then follow a green object, then follow a blue line, track a face, and finally play Rice Fragrance by Jay Chou.'

            #rectext = 'Describe the object to the left of the yellow block, then track it.'
            
            if rectext != "":
                print("Q:"+ rectext)
                try:
                    agent_plan_output = eval(Car_decision_Plan(rectext)) # Decision logic runs locally
                    response = agent_plan_output['response'] # Get what the robot wants to say
                except:
                    display_text = "Decision failed, please try again..."
                    print(display_text)
                    continue
                
                print("A:"+response)


                # Start speech thread so speaking can overlap with motion
                tts_thread = threading.Thread(target=Speak_Vioce)
                tts_thread.daemon = True  
                tts_thread.start()
                
                # Start action execution thread
                tts_thread = threading.Thread(target=Agent_Contorl)
                tts_thread.daemon = True  
                tts_thread.start()
                

            else :
                print('"No information recognized, please try again"')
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
            play_agent_image()
        except:
            Car_Reset() # Reset the car
    else:
        print("Please restart the program. If the issue persists, check whether network configuration has Internet access.")
        while True:
            time.sleep(0.1)

