import cv2
import numpy as np
import time
import os
import sys,PID
#sys.path.append('/home/pi/project_demo/lib')
from McLumk_Wheel_Sports import *


############## KCF Track  #################

# Load YOLO model
def load_yolo():
    classes = []
    with open("/home/pi/yolov3/coco.names", "r") as f:
        classes = [line.strip() for line in f.readlines()]
    
    # Load model with OpenCV DNN module
    net = cv2.dnn.readNetFromDarknet("/home/pi/yolov3/yolov3-tiny.cfg", "/home/pi/yolov3/yolov3-tiny.weights")
    
    # Set backend to OpenCV (fixes weight-loading issues)
    net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
    net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
    
    # Get output layers
    ln = net.getLayerNames()
    try:
        # OpenCV 3.4+ uses a different output-layer access pattern
        ln = [ln[i[0] - 1] for i in net.getUnconnectedOutLayers()]
    except IndexError:
        # OpenCV 4.x uses a flat list
        ln = [ln[i - 1] for i in net.getUnconnectedOutLayers()]
    
    return net, classes, ln

# Detect objects with YOLO
def detect_objects(img, net, output_layers, classes,target_class=None, confidence_threshold=0.5):
    (H, W) = img.shape[:2]
    
    # Create blob; use smaller input size for performance
    blob = cv2.dnn.blobFromImage(
        img, 
        1/255.0,  # Scale factor
        (224, 224),  # Smaller input size for higher speed
        swapRB=True, 
        crop=False
    )
    
    net.setInput(blob)
    outputs = net.forward(output_layers)
    
    boxes = []
    confidences = []
    classIDs = []
    
    for output in outputs:
        for detection in output:
            scores = detection[5:]
            classID = np.argmax(scores)
            confidence = scores[classID]
            
            if confidence > confidence_threshold:
                # Scale bounding box back to original image size
                box = detection[0:4] * np.array([W, H, W, H])
                (centerX, centerY, width, height) = box.astype("int")
                
                # Compute top-left corner of bounding box
                x = int(centerX - (width / 2))
                y = int(centerY - (height / 2))
                
                # Update lists
                boxes.append([x, y, int(width), int(height)])
                confidences.append(float(confidence))
                classIDs.append(classID)
    
    # Apply non-maximum suppression
    indices = cv2.dnn.NMSBoxes(boxes, confidences, confidence_threshold, 0.3)
    
    detected_objects = []
    if len(indices) > 0:
        for i in indices.flatten():
            x, y, w, h = boxes[i]
            label = classes[classIDs[i]]
            
            # If target class is specified, only return that class
            if target_class is None or label == target_class:
                detected_objects.append({
                    'box': (x, y, w, h),
                    'confidence': confidences[i],
                    'class': label
                })
    
    return detected_objects

# Calculate the Intersection over Union (IOU) of two bounding boxes
def calculate_iou(box1, box2):
    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2
    
    # Calculate intersection area
    xi1 = max(x1, x2)
    yi1 = max(y1, y2)
    xi2 = min(x1 + w1, x2 + w2)
    yi2 = min(y1 + h1, y2 + h2)
    
    inter_area = max(0, xi2 - xi1) * max(0, yi2 - yi1)
    
    # Calculate union region
    box1_area = w1 * h1
    box2_area = w2 * h2
    union_area = box1_area + box2_area - inter_area
    
    # Avoid division by zero
    iou = inter_area / union_area if union_area > 0 else 0
    return iou


def servo_reset():
    bot.Ctrl_Servo(1,90)
    bot.Ctrl_Servo(2,25)


def Track_Main_Food(boxx,boxy,boxw,boxh):
    servo_reset()
    # init YOLO
    net, classes, output_layers = load_yolo()
    target_class = None
    target_servox = 90
    target_servoy = 25
    
    
    # Servo PID (X-axis)
    Px_Servo = 0.6
    Ix_Servo = 0.2
    Dx_Servo = 0.01
    X_Middle_error = 160 # Image X-axis center
    X_track_PID = PID.PositionalPID(Px_Servo, Ix_Servo, Dx_Servo)
     
    # Servo PID (Y-axis)
    Py_Servo = 0.8 
    Iy_Servo = 0.2
    Dy_Servo = 0.01
    Y_Middle_error = 120 # Image Y-axis center
    Y_track_PID = PID.PositionalPID(Py_Servo, Iy_Servo, Dy_Servo) 

    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    
    imshow_num = 0
    
    if not cap.isOpened():
        print("open camera fail!")
        return
    
    ret, frame = cap.read()
    if not ret:
        print("error")
        return
    
    # Select initial tracking area
    bbox = (boxx,boxy,boxw,boxh)
    
    
    # Exit if selection is canceled
    if bbox == (0, 0, 0, 0):
        print("BOX Error!!!")
        cap.release()
        return

    
    # Initialize KCF tracker
    param = cv2.TrackerKCF.Params()
    param.detect_thresh = 0.2
    tracker = cv2.TrackerKCF_create(param)
    tracker.init(frame, bbox)
    
    
    lost_count = 0
    max_lost_frames = 15  # Allow more lost frames on Raspberry Pi
    tracking_state = "TRACKING"  # TRACKING, LOST, REACQUIRED
    last_valid_bbox = bbox
    #detection_fps = 0
    
    fps_counter = 0
    start_time = time.time()
    fps = 0
    

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Update tracker
        #tracker_start = time.time()
        success, bbox = tracker.update(frame)
        # tracker_time = time.time() - tracker_start
        
        if success:
            lost_count = 0
            tracking_state = "TRACKING"
            
            # Draw tracking box
            x, y, w, h = [int(i) for i in bbox]
            
            # Adjust servo movement with PID (object size cannot be estimated reliably)
            X_track_PID.SystemOutput = x + w/2
            X_track_PID.SetStepSignal(X_Middle_error)
            X_track_PID.SetInertiaTime(0.01, 0.1)
            #print(X_track_PID.SystemOutput)
            target_valuex = int(1500+X_track_PID.SystemOutput)
            target_servox = int((target_valuex-500)/10)
            # Move gimbal to PID target position
            if target_servox > 180:
                target_servox = 180
            if target_servox < 0:
                target_servox = 0     
            # Input Y-axis PID control parameter
            Y_track_PID.SystemOutput = y + h/2
            Y_track_PID.SetStepSignal(Y_Middle_error)
            Y_track_PID.SetInertiaTime(0.01, 0.1)
            target_valuey = int(850+Y_track_PID.SystemOutput)
            target_servoy = int((target_valuey-500)/10)                   
            #print("target_servoy %d", target_servoy)  
            if target_servoy > 110:
                target_servoy = 110
            if target_servoy < 0:
                target_servoy = 0          
            # Move gimbal to PID target position
            #robot.Servo_control(target_valuex,target_valuey)
                
            bot.Ctrl_Servo(1, target_servox)
            bot.Ctrl_Servo(2, target_servoy)
            
            
            last_valid_bbox = (x, y, w, h)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Display tracking status
            cv2.putText(frame, f"Tracking", (20, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Update target location information
            center_x = x + w // 2
            center_y = y + h // 2
            cv2.circle(frame, (center_x, center_y), 3, (0, 255, 0), -1)
            
        else:
            # stop_robot()  # Stop car
            lost_count += 1
            tracking_state = f"LOST: {lost_count}/{max_lost_frames}"
            # cv2.putText(frame, tracking_state, (20, 30), 
            #            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Draw a red box at the last known location
            x, y, w, h = [int(i) for i in last_valid_bbox]
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            
            # Trigger re-detection mechanism
            if lost_count > max_lost_frames // 3:  # Trigger re-detection earlier
                # Create search region near last known location
                search_margin = min(100, 50 + lost_count * 5)  # Dynamically adjust search range
                search_x1 = max(0, x - search_margin)
                search_y1 = max(0, y - search_margin)
                search_x2 = min(frame.shape[1], x + w + search_margin)
                search_y2 = min(frame.shape[0], y + h + search_margin)
                
                # Ensure search region is valid
                if search_x2 > search_x1 and search_y2 > search_y1:
                    # Extract search area
                    search_area = frame[search_y1:search_y2, search_x1:search_x2]
                    
                    # Draw search area
                    cv2.rectangle(frame, (search_x1, search_y1), 
                                 (search_x2, search_y2), (255, 255, 0), 2)
                    cv2.putText(frame, "Search Area", (search_x1, search_y1-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                    
                    # Re-detect every 5 frames (performance tradeoff)
                    if lost_count % 5 == 0 and search_area.size > 0:
                        # Use YOLO to detect target in search area
                        # det_start = time.time()
                        detected_objs = detect_objects(
                            search_area, net, output_layers, classes,
                            target_class=target_class,
                            confidence_threshold=0.4  # Lower confidence threshold
                        )
                        # detection_time = time.time() - det_start
                        # detection_fps = 1 / detection_time if detection_time > 0 else 0
                        
                        best_match = None
                        max_iou = 0.0
                        
                        for obj in detected_objs:
                            ox, oy, ow, oh = obj['box']
                            
                            # Convert to original image coordinates
                            abs_x = search_x1 + ox
                            abs_y = search_y1 + oy
                            abs_box = (abs_x, abs_y, ow, oh)
                            
                            iou = calculate_iou(last_valid_bbox, abs_box)
                            
                            # Select best match
                            if iou > max_iou:
                                max_iou = iou
                                best_match = abs_box
                        
                        # If matching target is found, reinitialize tracker
                        if best_match and max_iou > 0.2:  # Lower IOU threshold
                            # Update tracker
                            param = cv2.TrackerKCF.Params()
                            param.detect_thresh = 0.2
                            tracker = cv2.TrackerKCF_create(param)
                            tracker.init(frame, best_match)
                            lost_count = 0
                            tracking_state = "REACQUIRED"
                            
                            # Draw reacquired box
                            x, y, w, h = [int(i) for i in best_match]
                            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 165, 255), 2)
                            cv2.putText(frame, "Reacquired!", (x, y-10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
        
        # FPS
        fps_counter += 1
        current_time = time.time()
        elapsed_time = current_time - start_time
        if elapsed_time >= 1.0:  
            fps = fps_counter / elapsed_time
            start_time = current_time
            fps_counter = 0
        
                
        imshow_num +=1
        if imshow_num%2==0:
            cv2.putText(frame, f"FPS: {fps:.1f}", (20, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 1)
            cv2.putText(frame, f"State: {tracking_state}", (20, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.imshow("Track_Food", frame)
            imshow_num = 0
        
        
        
        key = cv2.waitKey(1)
        if key == ord('q') or key == 27: 
            break
            
    
    servo_reset()
    cap.release()
    cv2.destroyAllWindows()
    


#############   BIG Model  ##########

import base64
from openai import OpenAI

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from API_KEY import *

SYSTEM_PROMPT ='''
            I will tell you the object to track. Return only the top-left and bottom-right pixel coordinates.
            Example: if top-left is (120,140) and bottom-right is (200,210), reply with [120,140,200,210] only.
            Image size is 320x240 pixels, with origin at (0,0) and bottom-right at (320,240).
            My instruction is:
'''



    # Base64 encoding format
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

def QwenVL_api_picture(PROMPT='track the object above the building block'):
    base64_image = encode_image("./AI_CarAgent_en/myrec.jpeg")
    client = OpenAI(
        # If environment variable is not configured, replace with your API Key: api_key="sk-xxx"
        api_key= TONYI_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    completion = client.chat.completions.create(
        model="qwen-vl-max-latest",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}, 
                    },
                    {"type": "text", 
                     "text": SYSTEM_PROMPT + PROMPT
                    },
                ],
            }
        ],
    )
    #print(completion.model_dump_json())
    # print('Large model call succeeded!')
    result = eval(completion.choices[0].message.content)
    print(result)
    # img_bgr = cv2.imread('/home/pi/RaspberryPi-CM4-main/demos/speech_ai_file/myrec.jpeg')
    # img_bgr = cv2.rectangle(img_bgr, (result[0], result[1]), (result[2], result[3]), [0, 255, 255], thickness=2)
    # cv2.imwrite('./testt.jpg', img_bgr)
    return result




def take_photo_Track():
    cv2.destroyAllWindows()
    print("camera open Track")
    
    bot.Ctrl_Servo(1,90)
    bot.Ctrl_Servo(2,10)
    
    time.sleep(2)

    time.sleep(0.5)
    cap=cv2.VideoCapture(0)
    cap.set(3,320)
    cap.set(4,240)

    path = "./AI_CarAgent_en/"
    ret, image  = cap.read() 
    filename = "myrec"
    cv2.imwrite(path + filename + ".jpeg", image)
    image = cv2.resize(image, (320, 240))
    time.sleep(1)
    cap.release()
    cv2.destroyAllWindows()
    print("camera close")
    

    
    
def Tarck_Food_main(strname='track the object next to the cola'):
    try:
        # Take photo
        time.sleep(1)
        take_photo_Track()
        result_my = QwenVL_api_picture(strname)
        
        bot.Ctrl_BEEP_Switch(1) 
        time.sleep(0.5)
        bot.Ctrl_BEEP_Switch(0)
        
        # Replace with coordinates returned by the model
        Track_Main_Food(result_my[0], result_my[1], result_my[2]-result_my[0], result_my[3]-result_my[1])
    
    except:
        servo_reset() # Reset servos
        cv2.destroyAllWindows()


objname = sys.argv[1] 
Tarck_Food_main(objname)
