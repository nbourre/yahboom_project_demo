from McLumk_Wheel_Sports import *
import time,os,subprocess
from Car_tts import Car_Xinghou_speaktts

from car_tts_en import Xinghou_speaktts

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

# Move forward
def Car_Forword(speed=40,mytime=1):
    move_forward(speed)
    time.sleep(mytime)
    stop_robot()
    time.sleep(0.2)

    
# Move backward
def Car_back(speed=40,mytime=1):
    move_backward(speed)
    time.sleep(mytime)
    stop_robot()
    time.sleep(0.2)
    

# Turn left in place
def Car_left(speed=50,mytime=1):
    rotate_left(speed)
    time.sleep(mytime)
    stop_robot()
    time.sleep(0.2)


# Turn right in place
def Car_right(speed=50,mytime=1):
    rotate_right(speed)
    time.sleep(mytime)
    stop_robot()
    time.sleep(0.2)
    
    
# Translate left
def Car_left_translation(speed=45,mytime=1):
    move_left(speed)
    time.sleep(mytime)
    stop_robot()
    time.sleep(0.2)
    
    
    
# Translate right
def Car_right_translation(speed=45,mytime=1):
    move_right(speed)
    time.sleep(mytime)
    stop_robot()
    time.sleep(0.2)
    
    
## Servo actions
# Nod
def Car_servo_nod():
    for i in range(2):
        bot.Ctrl_Servo(2, 25)
        time.sleep(0.3)
        bot.Ctrl_Servo(2, 100)
        time.sleep(0.3)
    bot.Ctrl_Servo(2, 25) # Restore the center position


# Shake head
def Car_servo_sayno():
    for i in range(2):
        bot.Ctrl_Servo(1, 60)
        time.sleep(0.3)
        bot.Ctrl_Servo(1, 120)
        time.sleep(0.3)
    bot.Ctrl_Servo(1, 90) # Restore the center position
    
    
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import TTS_IAT_Tongyi
# Get obstacle distance
def Get_dis_obstacle():
    time.sleep(1)
    bot.Ctrl_Ulatist_Switch(1) # Enable distance measurement
    time.sleep(0.1)
    for i in range(3):
        diss_H =bot.read_data_array(0x1b,1)[0]
        diss_L =bot.read_data_array(0x1a,1)[0]
        dis = diss_H << 8 | diss_L
        time.sleep(0.1)
    bot.Ctrl_Ulatist_Switch(0) # Disable distance measurement
    
    if dis<250:
        # Speak the obstacle distance
        tts_text="The obstacle distance is: "+str(dis)+"mm"
        print("A:"+tts_text)
        while is_mplayer_playing():  # Wait for the current audio playback to finish
            pass
        if TTS_IAT_Tongyi:
            tonyi_tts(tts_text)
        else:
            Car_Xinghou_speaktts(tts_text)
            
    else:
        while is_mplayer_playing():  # Wait for the current audio playback to finish
            pass
        os.system("mplayer ./Car_Choreography/noobstacle.mp3 < /dev/null > /dev/null 2>1 &")
        print("A:No obstacle detected")
        time.sleep(0.5)
        
        
# Get obstacle distance
def Get_dis_obstacle_en():
    time.sleep(1)
    bot.Ctrl_Ulatist_Switch(1) # Enable distance measurement
    time.sleep(0.1)
    for i in range(3):
        diss_H =bot.read_data_array(0x1b,1)[0]
        diss_L =bot.read_data_array(0x1a,1)[0]
        dis = diss_H << 8 | diss_L
        time.sleep(0.1)
    bot.Ctrl_Ulatist_Switch(0) # Disable distance measurement
    
    if dis<250:
        # Speak the obstacle distance
        tts_text="The distance of the obstacle is:"+str(dis)+"mm"
        print("A:"+tts_text)
        while is_mplayer_playing():  # Wait for the current audio playback to finish
            pass
        
        Xinghou_speaktts(tts_text)
            
    else:
        while is_mplayer_playing():  # Wait for the current audio playback to finish
            pass
        os.system("mplayer ./Car_Choreography/noobstacle_en.mp3 < /dev/null > /dev/null 2>1 &")
        print("A:No obstacles detected")
        time.sleep(0.5)


# Control RGB light color
def Car_RGB_Control(R,G,B):
    bot.Ctrl_WQ2812_brightness_ALL(R,G,B)

# Turn off RGB lights
def Close_RGB():
    bot.Ctrl_WQ2812_ALL(0,7)
    
    
# Reset the car state
def Car_Reset():
    Close_RGB()
    bot.Ctrl_Ulatist_Switch(0) # Disable distance measurement
    bot.Ctrl_Servo(1, 90) 
    bot.Ctrl_Servo(2, 25)
    stop_robot()
    
    