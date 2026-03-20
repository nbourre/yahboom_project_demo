from Raspbot_Lib import Raspbot
color = Raspbot()


# Mapping from color name to LED color ID
color_to_number = {
        'red': 0,
        'green': 1,
        'blue': 2,
        'yellow': 3
    }
def light_2leds(color1,color2):
    # Get LED color IDs for both colors
    color1_number = color_to_number.get(color1, None)
    color2_number = color_to_number.get(color2, None)

    # Assign LEDs
    for i in range(1, 6):  # First 5 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color1_number)
    for i in range(6, 11):  # Last 5 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color2_number)

def light_3leds(color1,color2,color3):
    # Get LED color IDs for all three colors
    color1_number = color_to_number.get(color1, None)
    color2_number = color_to_number.get(color2, None)
    color3_number = color_to_number.get(color3, None)

    # Assign LEDs
    for i in range(1, 4):  # First 3 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color1_number)
    for i in range(4, 8):  # Middle 4 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color2_number)
    for i in range(8, 11):  # Last 3 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color3_number)

def light_4leds(color1,color2,color3,color4):
    # Get LED color IDs for all four colors
    color1_number = color_to_number.get(color1, None)
    color2_number = color_to_number.get(color2, None)
    color3_number = color_to_number.get(color3, None)
    color4_number = color_to_number.get(color4, None)

    # Assign LEDs
    for i in range(1, 4):  # First 3 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color1_number)
    for i in range(4, 6):  # Next 2 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color2_number)
    for i in range(6, 8):  # Next 2 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color3_number)
    for i in range(9, 11):  # Last 3 LEDs
        color.Ctrl_WQ2812_Alone(i, 1, color4_number)
    
def light_leds(unique_colors):
    if(len(unique_colors)==0):
        color.Ctrl_WQ2812_ALL(0,0)
    elif(len(unique_colors)==1):
        color.Ctrl_WQ2812_ALL(1,color_to_number.get(*unique_colors, None))
    elif(len(unique_colors)==2):
        light_2leds(*unique_colors)
    elif(len(unique_colors)==3):   
        light_3leds(*unique_colors)
    elif(len(unique_colors)==4):   
        light_4leds(*unique_colors)