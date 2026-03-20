#!/usr/bin/env python3
# coding: utf-8
import os
import time,sys
import cv2 as cv
import numpy as np
import tensorflow as tf
from numpy import random
from timeit import default_timer as timer
from tensorflow.compat.v1.keras import backend as K
from tensorflow.keras.layers import Input
from tensorflow.keras.layers import Lambda
from tensorflow.keras.models import Model
from PIL import ImageFont, ImageDraw, Image
from nets.yolo4_tiny import yolo_body, yolo_eval
from utils.utils import letterbox_image
from fps import FPS
gpus = tf.config.experimental.list_physical_devices(device_type='GPU')
for gpu in gpus: tf.config.experimental.set_memory_growth(gpu, True)
sys.path.append('/home/pi/software/oled_yahboom/')
from yahboom_oled import *
class garbage_identify:
    def __init__(self):
        # Create an OLED object Create an oled object
        self.oled = Yahboom_OLED(debug=False)
        self.oled.init_oled_process() #Initialize the OLED process Initialize oled process
        self.oled.clear()
        self.oled.add_line("garbage_type:", 1)
        self.oled.add_line("None", 3)
        self.oled.refresh()
        self.score = 0.5
        self.iou = 0.3
        self.eager = False
        # FPS tracker
        self.fps = FPS()
        self.anchors_path = '/home/pi/project_demo/08.AI_Visual_Interaction_Course/07.Garbage_identification_yolov4tiny/model_data/yolo_anchors.txt'
        self.classes_path = '/home/pi/project_demo/08.AI_Visual_Interaction_Course/07.Garbage_identification_yolov4tiny/model_data/garbage.txt'
        self.model_path = '/home/pi/project_demo/08.AI_Visual_Interaction_Course/07.Garbage_identification_yolov4tiny/model_data/garbage.h5'
        self.font_path = '/home/pi/project_demo/08.AI_Visual_Interaction_Course/07.Garbage_identification_yolov4tiny/font/Block_Simplified.TTF'
        self.class_names = self._get_class()
        self.anchors = self._get_anchors()
        self.model_image_size = (416, 416)
        if not self.eager:
            tf.compat.v1.disable_eager_execution()
            self.sess = K.get_session()
        self.generate()
        # Use different colors for each class box
        self.colors = [[random.randint(0, 255) for _ in range(3)] for _ in range(len(self.class_names))]
        self.garbage_index = 0
    # Get all class labels
    def _get_class(self):
        # Expand file path
        classes_path = os.path.expanduser(self.classes_path)
        # Open file and read line by line
        with open(classes_path) as f: class_names = f.readlines()
        # Put labels into list
        class_names = [c.strip() for c in class_names]
        return class_names

    # Get all anchors
    def _get_anchors(self):
        anchors_path = os.path.expanduser(self.anchors_path)
        with open(anchors_path) as f: anchors = f.readline()
        anchors = [float(x) for x in anchors.split(',')]
        return np.array(anchors).reshape(-1, 2)

    # Build model and output tensors
    def generate(self):
        model_path = os.path.expanduser(self.model_path)
        assert model_path.endswith('.h5'), 'Keras model or weights must be a .h5 file.'
        # Count anchors
        num_anchors = len(self.anchors)
        num_classes = len(self.class_names)
        # Load model weights (build graph first)
        self.yolo_model = yolo_body(Input(shape=(None, None, 3)), num_anchors // 2, num_classes)
        self.yolo_model.load_weights(self.model_path)
        print('{} model, anchors, and classes loaded.'.format(model_path))
        if self.eager:
            self.input_image_shape = Input([2, ], batch_size=1)
            inputs = [*self.yolo_model.output, self.input_image_shape]
            outputs = Lambda(yolo_eval, output_shape=(1,), name='yolo_eval',
                             arguments={'anchors': self.anchors, 'num_classes': len(self.class_names),
                                        'frame_shape': self.model_image_size,
                                        'score_threshold': self.score, 'eager': True})(inputs)
            self.yolo_model = Model([self.yolo_model.input, self.input_image_shape], outputs)
        else:
            self.input_image_shape = K.placeholder(shape=(2,))
            self.boxes, self.scores, self.classes = yolo_eval(self.yolo_model.output, self.anchors,
                                                              num_classes, self.input_image_shape,
                                                              score_threshold=self.score, iou_threshold=self.iou)

    # Detect objects in image
    def detect_image(self, image):
        # Convert format: BGR to RGB
        image = cv.cvtColor(image, cv.COLOR_BGR2RGB)
        # Convert to PIL image
        image = Image.fromarray(np.uint8(image))
        # Resize image to model input shape
        new_image_size = self.model_image_size
        boxed_image = letterbox_image(image, new_image_size)
        image_data = np.array(boxed_image, dtype='float32')
        image_data /= 255.
        image_data = np.expand_dims(image_data, 0)  # Add batch dimension.
        if self.eager:
            # Prediction results
            input_image_shape = np.expand_dims(np.array([image.size[1], image.size[0]], dtype='float32'), 0)
            out_boxes, out_scores, out_classes = self.yolo_model.predict([image_data, input_image_shape])
        else:
            # Prediction results
            out_boxes, out_scores, out_classes = self.sess.run(
                [self.boxes, self.scores, self.classes],
                feed_dict={
                    self.yolo_model.input: image_data,
                    self.input_image_shape: [image.size[1], image.size[0]],
#                     K.learning_phase(): 0
                })
        msg = {}
        a=b=0
        for i, c in list(enumerate(out_classes)):
            predicted_class = self.class_names[c]
            box = out_boxes[i]
            score = out_scores[i]
            top, left, bottom, right = box
            top = top - 5
            left = left - 5
            bottom = bottom + 5
            right = right + 5
            top = max(0, np.floor(top + 0.5).astype('int32'))
            left = max(0, np.floor(left + 0.5).astype('int32'))
            bottom = min(image.size[1], np.floor(bottom + 0.5).astype('int32'))
            right = min(image.size[0], np.floor(right + 0.5).astype('int32'))
            label = '{}: {:.2f}'.format(predicted_class, score)
            label = label.encode('utf-8')
            # return box,label
            x = (right + left) / 2
            y = (bottom + top) / 2
            r = 5
            # Create drawing context
            draw = ImageDraw.Draw(image)
            # Draw center point
            draw.ellipse((x - r, y - r, x + r, y + r), fill=tuple(self.colors[int(-i)]))
            # Draw bounding box
            draw.rectangle((left, top, right, bottom), outline=tuple(self.colors[int(i)]), width=10)
            # Set font
            fontStyle = ImageFont.truetype(self.font_path, size=35, encoding="utf-8")
            # Draw label text
            draw.text((left, top-40), str(label, 'UTF-8'), fill=(255, 0, 0), font=fontStyle)
            labelstr=str(label, 'UTF-8')
            self.oled.clear()
            self.oled.add_line("garbage_type:", 1)
            self.oled.add_line(labelstr, 3)
            self.oled.refresh()
            # Compute object position in image
#                 (a, b) = (round(((x - 320) / 4000), 5), round(((240 - y) / 3000 + 0.265) * 0.95, 5))
            (a, b) = (round(((x - 320) / 4000), 5), round(((480 - y) / 3000) * 0.8+0.19, 5))
            msg[predicted_class] = (a, b)
            del draw
        if(a==0):
            self.oled.clear()
            self.oled.add_line("garbage_type:", 1)
            self.oled.add_line("None", 3)
            self.oled.refresh()
        end = timer()
        # print(end - start)
        image = cv.cvtColor(np.array(image), cv.COLOR_RGB2BGR)
        return image, msg

    def garbage_run(self, img):
        '''
        Run garbage-recognition pipeline.
        :param image: original image
        :return: recognized image and recognition info (name, pos)
        '''
        # Normalize the input image size
        img = cv.resize(img, (640, 480))
        txt0 = 'Model-Loading...'
        msg = {}
        self.fps.update()
        self.fps.show_fps(img)
        if self.garbage_index < 3:
            cv.putText(img, txt0, (190, 50), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            self.garbage_index += 1
            return img, msg
        if self.garbage_index >= 3:
            # Create message container
            try: img, msg = self.detect_image(img)  # Get the recognition result
            except Exception: None#print("get_pos NoneType")
            return img, msg

    


