#Execute layer calling function

from Car_base_control import * # Basic actions
from Car_avoid_api import * # Obstacle avoidance actions
from Car_music_api import * # Online music player
from Track_color_api import * # Color tracking, line following, face following, and object-tracking interface

from Car_agent_Image import * # Locally implemented agent
from Car_dify_API import Car_Agent_Plan_Image_Dify # Import the local Dify agent
 
from car_tts_en import Xinghou_speaktts # Speech synthesis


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
    Xinghou_speaktts(exeute_relay)
    
    speak_execute_tts = 0

def safe_eval(expression):
    if expression.isidentifier():
        raise SyntaxError(
            f"Function '{expression}' must be called with parentheses. "
            f"Use '{expression}()' instead of '{expression}'."
        )
    global  g_fail_ex
    g_fail_ex =0 # Reset after successful execution
    return eval(expression)



def Car_decison_action(decision_str='Decision makers input parameters'):
    
    global speak_execute_tts,exeute_relay,g_fail_ex
    take_photo_agent() # Take a photo
    time.sleep(1)
    
    print("Action:"+decision_str)    
    try: 
        if DIFY_SWITCH ==False:
            agent_plan_execute = eval(Car_Agent_Plan_Image(decision_str))
        else:
            agent_plan_execute = eval(Car_Agent_Plan_Image_Dify(decision_str)) #dify
            
        exeute_relay = agent_plan_execute['response'] 
    except:
        display_text = "Error in obtaining action information, please try again..."
        print(display_text)
        return
    
    if g_fail_ex == 0: # Do not play audio again during retry
        print("A:"+exeute_relay)
        execute_Vioce()
        # Start the speech thread so it can speak while moving
        # tts_thread = threading.Thread(target=execute_Vioce)
        # tts_thread.daemon = True  
        # tts_thread.start()
    
    
    for each in agent_plan_execute['function']: # Run each planned function from the agent
        if xuanxin == 1:
            print("Interrupted by wake-up, please rephrase the command")
            return 
        
        try: 
            print('Start executing action', each)
            eval(each)
        except:
            g_fail_ex = g_fail_ex+1
            if g_fail_ex == 1: # Action execution failed
                print("Action try Start again!")
                os.system("pkill mplayer") # Only this time will playback thread audio be stopped
                time.sleep(0.5)
                Xinghou_speaktts('Action execution failed, prepare to try again')
                return 1
            elif g_fail_ex>1:
                print("Action fail!")
                Xinghou_speaktts('Action execution failed, end task prematurely')
                g_fail_ex =0
                return 2
    
    while speak_execute_tts == 1:
        #print("wait")
        if xuanxin == 1:
            return # Interrupt has already been triggered
