# !/usr/bin/env python
# coding: utf-8
import random
import cv2 as cv
import numpy as np
import tkinter as tk


class update_hsv:
    def __init__(self):
        '''
        Initialize parameters.
        '''
        self.image = None
        self.binary = None
        self.hsvname = None
        self.detected_colors = []  # Store names of detected colors
        self.detected_colors_xy = []  # Store center points of detected colors
    def Image_Processing(self, hsv_range):
        '''
        Use morphology to remove small noise.
        :param img: input image
        :return: detected contour points (coordinates)
        '''
        (lowerb, upperb) = hsv_range
        # Copy original image to avoid side effects during processing
        color_mask = self.image.copy()
        # Convert image to HSV
        hsv_img = cv.cvtColor(self.image, cv.COLOR_BGR2HSV)
        # Keep pixels within the configured range
        color = cv.inRange(hsv_img, lowerb, upperb)
        # Set non-mask region to black
        color_mask[color == 0] = [0, 0, 0]
        # Convert image to grayscale
        gray_img = cv.cvtColor(color_mask, cv.COLOR_RGB2GRAY)
        # Get structuring element
        kernel = cv.getStructuringElement(cv.MORPH_RECT, (5, 5))
        # Morphological close operation
        dst_img = cv.morphologyEx(gray_img, cv.MORPH_CLOSE, kernel)
        # Binary thresholding
        ret, binary = cv.threshold(dst_img, 10, 255, cv.THRESH_BINARY)
        # Get contour points (Python 2 and 3 API differs slightly here)
        # _, contours, heriachy = cv.findContours(binary, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE) #python2
        contours, heriachy = cv.findContours(binary, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)  # python3
        return contours, binary

    def draw_contours(self, hsv_name, contours):
        '''
        Draw contours using polygon approximation.
        '''
        self.hsvname=None
        for i, cnt in enumerate(contours):
            # Calculate contour moments
            mm = cv.moments(cnt)
            if mm['m00'] == 0:
                continue
            cx = mm['m10'] / mm['m00']
            cy = mm['m01'] / mm['m00']
            # Get contour center
            (x, y) = (np.int_(cx), np.int_(cy))
            # Calculate the contour area
            area = cv.contourArea(cnt)
            # Area greater than 10000
            if area > 800:
                # Draw the center point
                cv.circle(self.image, (x, y), 5, (0, 0, 255), -1)
                # Compute minimum-area rectangle
                rect = cv.minAreaRect(cnt)
                # Get box corner vertices
                box = cv.boxPoints(rect)
                # Convert to integer type
                box = np.int0(box)
                # Draw minimum rectangle
                cv.drawContours(self.image, [box], 0, (255, 0, 0), 2)
                cv.putText(self.image, hsv_name, (int(x - 15), int(y - 15)),
                           cv.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)
                self.hsvname=hsv_name
                self.detected_colors.append(self.hsvname)
                self.detected_colors_xy.append([x,y])

        return self.detected_colors,self.detected_colors_xy



    def get_contours(self, img, color_hsv):
        binary = None
        self.hsvname=None
        # Normalize input image size
        self.image = cv.resize(img, (320, 240), )
        for key, value in color_hsv.items():
            # Detect contour points
            color_contours, binary = self.Image_Processing(color_hsv[key])
            # Draw detection image and control tracking
            self.detected_colors,self.detected_colors_xy=self.draw_contours(key, color_contours)
        colors= self.detected_colors.copy()
        xy_coordinate = self.detected_colors_xy.copy()
        self.detected_colors.clear()  
        self.detected_colors_xy.clear() 
        return self.image, binary,colors,xy_coordinate
        

