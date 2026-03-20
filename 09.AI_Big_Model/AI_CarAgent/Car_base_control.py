from McLumk_Wheel_Sports import *
import time,os,subprocess
from Car_tts import Car_Xinghou_speaktts
from Car_tongyi_tts import tonyi_tts # Alibaba speech synthesis

import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import TTS_IAT_Tongyi

xuanxin = 0 # Wake-up flag
g_fail = 0 # Action execution failure flag, usually triggered by function interfaces returned by the LLM

# Set a task as a predicted guaranteed failure
def Set_Fail_Flag(flag):
    global g_fail
    g_fail = 2
    
def Get_Fail_Falg():
    global g_fail
    return g_fail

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
    

# Turn left in place for one full rotation
def Car_left(speed=50,mytime=1):
    rotate_left(speed)
    time.sleep(mytime)
    stop_robot()
    time.sleep(0.2)


# Turn right in place for one full rotation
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
        os.system("mplayer ./AI_CarAgent/noobstacle.mp3 < /dev/null > /dev/null 2>1 &")
        print("A:No obstacle detected")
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
    bot.Ctrl_Servo(1, 90) # Restore the center position
    bot.Ctrl_Servo(2, 25) # Restore the center position
    stop_robot()
    


import cv2
# Open the camera and capture a photo
def take_photo_agent():
    time.sleep(1) # Wait 1 second
    cap=cv2.VideoCapture(0)
    cap.set(3,320*2)
    cap.set(4,240*2)

    path = "./AI_CarAgent/"  
    ret, image = cap.read()
    filename = "rec"
    cv2.imwrite(path + filename + ".jpg", image)
    time.sleep(1)
    cap.release()
    print("Photos to record")
    print("camera close")


# def Image_Describe(tt = 1):
#     img = cv2.imread("./AI_CarAgent/rec.jpg")
#     cv2.imshow('image',img)
#     cv2.waitKey(1)
#     time.sleep(3)
#     cv2.destroyAllWindows()
    
