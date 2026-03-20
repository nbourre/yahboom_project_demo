# Execution-layer function calls

from Car_base_control import * # Basic actions
from Car_avoid_api import * # Obstacle avoidance actions
from Car_music_api import * # Online music player
from Track_color_api import * # Color tracking, line following, face following, object tracking, and scene description

from Car_agent_Image import * # Locally implemented agent
from Car_agent_Online import Car_Tongyi_Image_Agent # Online agent

from Car_tongyi_tts import tonyi_tts # Alibaba speech synthesis
from Car_tts import Car_Xinghou_speaktts # Speech synthesis and playback
# from Car_image_api import Image_Describe

import os,sys,time,threading
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from API_KEY import *

exeute_relay = ''
# Speech playback flag
speak_execute_tts = 0
g_fail_ex = 0

def execute_Vioce():
    global exeute_relay,speak_execute_tts
    speak_execute_tts = 1
    if TTS_IAT_Tongyi:
        tonyi_tts(exeute_relay)
    else:
        Car_Xinghou_speaktts(exeute_relay)
    
    speak_execute_tts = 0

def safe_eval(expression):
    # Check whether the expression is only a single identifier (function name)
    if expression.isidentifier():
        raise SyntaxError(
            f"Function '{expression}' must be called with parentheses. "
            f"Use '{expression}()' instead of '{expression}'."
        )
    global  g_fail_ex
    g_fail_ex =0 # Reset after successful execution
    return eval(expression)



def Car_decison_action(decision_str='Decision-layer input parameter'):
    
    global speak_execute_tts,exeute_relay,g_fail_ex
    take_photo_agent() # Take a photo
    time.sleep(1)
        
    #decision_str = 'Set the lights to green, then follow a sky-colored line, and finally track a face.'
    print("Action:"+decision_str)    
    try: 
        if AI_Agent:
            agent_plan_execute = eval(Car_Tongyi_Image_Agent(decision_str))# Online agent
        else: 
            agent_plan_execute = eval(Car_Agent_Plan_Image(decision_str))# Calls the local agent
            
        #print('Planned agent actions:\n', agent_plan_output)
        exeute_relay = agent_plan_execute['response'] # Get what the robot wants to say
    except:
        display_text = "Failed to retrieve action information, please try again..."
        print(display_text)
        return
    
    if g_fail_ex == 0: # Do not play audio again during retry
        print("A:"+exeute_relay)
        execute_Vioce()
        # # Start a speech thread so it can speak while moving
        # tts_thread = threading.Thread(target=execute_Vioce)
        # tts_thread.daemon = True  
        # tts_thread.start()
    
    
    for each in agent_plan_execute['function']: # Run each planned function from the agent
        if xuanxin == 1:
            print("Interrupted by wake word. Please say the command again.")
            return 0 # Interrupt has already been triggered
        try: 
            print('Starting action execution', each)
            safe_eval(each)
        except:
            g_fail_ex = g_fail_ex+1
            if g_fail_ex == 1: # Action execution failed
                print("Action try Start again!")
                os.system("pkill mplayer") # Only this time will playback thread audio be stopped
                time.sleep(0.5)# Brief pause
                if TTS_IAT_Tongyi:
                    tonyi_tts('Action execution failed. Preparing to try again.')
                else:
                    Car_Xinghou_speaktts('Action execution failed. Preparing to try again.')
                return 1
            elif g_fail_ex>1:
                print("Action fail!")
                if TTS_IAT_Tongyi:
                    tonyi_tts('Action execution failed. Ending the task early.')
                else:
                    Car_Xinghou_speaktts('Action execution failed. Ending the task early.')
                g_fail_ex =0# Clear the failure count
                return 2
            
            
    
    while speak_execute_tts == 1:
        #print("wait")
        if xuanxin == 1:
            return 0 # Interrupt has already been triggered


