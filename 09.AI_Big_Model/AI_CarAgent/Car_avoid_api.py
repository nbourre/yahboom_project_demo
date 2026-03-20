#!/usr/bin/python3
# -*- coding: UTF-8 -*-
import sys
sys.path.append('/home/pi/project_demo/lib')
# Import the Mecanum car driver library
from McLumk_Wheel_Sports import *



def car_avoid_api(fardis = 200,Stopflag = 1):
    speed = 20  # Set vehicle speed
    bot.Ctrl_Ulatist_Switch(1)
    time.sleep(0.1)  # Give the ultrasonic sensor some time to measure
    
    while True:
        # Read distance from the ultrasonic sensor
        diss_H =bot.read_data_array(0x1b,1)[0]
        diss_L =bot.read_data_array(0x1a,1)[0]
        dis = diss_H << 8 | diss_L 

        # Print distance
        # print(f"Ultrasonic Distance: {dis} mm")
        time.sleep(0.05)  # Read the distance every second

        if dis > fardis:
            #print(f"Obstacle is very close, distance: {dis} mm")
            move_forward(speed)
            time.sleep(0.1)
        

        else:
            if Stopflag == 1: #A stop is required
                # print("istopping")
                stop_robot()
                time.sleep(0.2)
                stop_robot()
                
            bot.Ctrl_Ulatist_Switch(0) #Disable distance measurement
            return



