 
# Import cv-related libraries
import cv2
import numpy as np
from PIL import ImageFont
from PIL import Image
from PIL import ImageDraw
# Import dependencies
import hyperlpr3 as lpr3
 
 
def draw_plate_on_image(img, box, text, font):
    x1, y1, x2, y2 = box
    cv2.rectangle(img, (x1, y1), (x2, y2), (225, 32, 39), 2, cv2.LINE_AA)
    cv2.rectangle(img, (x1, y1 - 20), (x2, y1), (225, 32, 39), -1)
    data = Image.fromarray(img)
    draw = ImageDraw.Draw(data)
    draw.text((x1 + 1, y1 - 18), text, (255, 255, 255), font=font)
    res = np.asarray(data)
    return res
 
 
# Load Chinese font
font_ch = ImageFont.truetype("platech.ttf", 20, 0)
 
# Initialize recognizer object
catcher = lpr3.LicensePlateCatcher(detect_level=lpr3.DETECT_LEVEL_LOW)#DETECT_LEVEL_HIGH640*640
# Read image
image = cv2.imread("赣B11D33.png")
try:
    # Run recognition algorithm
    results = catcher(image)
    for code, confidence, type_idx, box in results:
        # Parse data and draw
        text = f"{code} - {confidence:.2f}"
        image = draw_plate_on_image(image, box, text, font=font_ch)

    # Show detection result
    cv2.imshow("LicensePlate", image)
    cv2.waitKey(0)
except KeyboardInterrupt:
    cv2.destroyAllWindows()

