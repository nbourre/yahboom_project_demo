# Main entry point, English version

from Car_audio import * # Wake up and record audio

from car_speak_iat_en import rec_wav_music_en # Speech recognition
from car_tts_en import Xinghou_speaktts # Speech synthesis and playback


from Car_decision_agent import * # Decision-layer agent
from Car_execute_api import Car_decison_action # Execute functions from the execution-layer agent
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
    Xinghou_speaktts(response)
    
    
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
                Xinghou_speaktts('Unable to implement task steps, end task prematurely')
                break # End the task early
            
            
            print('Start executing action', each)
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
            
            xuanxin = 1
            os.system("pkill mplayer") 
            PIDkill_process('./AI_CarAgent_en/Track_color_Follow_api.py')
            PIDkill_process('./AI_CarAgent_en/Track_color_line_api.py')
            PIDkill_process('./AI_CarAgent_en/Track_Face_Follow_api.py')
            PIDkill_process('./AI_CarAgent_en/Track_Food_api.py')
            Car_Reset() # Reset the car
            time.sleep(.2)
            os.system('mplayer ./ihere_en.wav') 
            time.sleep(0.5)
            
            if os.path.exists(SAVE_FILE):
                 os.remove(SAVE_FILE)
            time.sleep(0.2)

            start_recording()

            time.sleep(0.2)
            rectext = rec_wav_music_en()# Run speech recognition
            #rectext = 'what do you see'
            
            if rectext != "":
                print("Q:"+ rectext)
                try:
                    agent_plan_output = eval(Car_decision_Plan(rectext)) 
                    response = agent_plan_output['response']
                except:
                    display_text = "Decision failed, please try again..."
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
            play_agent_image()
        except:
            Car_Reset()
    else:
        print("Please restart the program. If the problem is not resolved, check if the network configuration can access the internet")
        while True:
            time.sleep(0.1)

