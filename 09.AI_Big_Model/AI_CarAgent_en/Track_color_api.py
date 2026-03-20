import sys,os
import time
import subprocess

#Open it with Python for better results
def Track_Follow_color(strcolor='red'):
    process = subprocess.Popen(['python', './AI_CarAgent_en/Track_color_Follow_api.py',strcolor])
    while True:
        time.sleep(1)
        if process.poll() is not None:
            #print("The color-following program has ended")
            break
        # else:
        #     print("Another program is still running")
            


def Track_line(colorline = 'red'):
    process = subprocess.Popen(['python', './AI_CarAgent_en/Track_color_line_api.py',colorline])
    while True:
        time.sleep(1)
        if process.poll() is not None:
            #print("The color line-following program has ended")
            break
        
def Track_Face_Follow():
    process = subprocess.Popen(['python', './AI_CarAgent_en/Track_Face_Follow_api.py'])
    while True:
        time.sleep(1)
        if process.poll() is not None:
            #print("The face-following program has ended")
            break
        
def Tarck_Food(strname='Track Food of forword'):
    process = subprocess.Popen(['python', './AI_CarAgent_en/Track_Food_api.py',strname])
    while True:
        time.sleep(1)
        if process.poll() is not None:
            #print("The object-tracking program has ended")
            break
        
def Image_Describe(str='what can you see'):
    process = subprocess.Popen(['python', './AI_CarAgent_en/Car_image_api_en.py',str])
    while True:
        time.sleep(1)
        if process.poll() is not None:
            #print("The description task has ended")
            break
        # else:
        #     print("Another program is still running")