import os,base64
from http import HTTPStatus
from dashscope import Application

import os,sys
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *





def image_to_base64(image_path):
    """Convert a local image to a Base64-encoded string."""
    with open(image_path, 'rb') as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    
    # Infer the MIME type from the file extension
    ext = os.path.splitext(image_path)[1].lower()
    mime_type = {
        '.jpg': 'jpeg',
        '.jpeg': 'jpeg',
        '.png': 'png',
        '.gif': 'gif',
        '.bmp': 'bmp',
        '.webp': 'webp'
    }.get(ext, 'jpeg')  # Default to jpeg
    
    return f"data:image/{mime_type};base64,{encoded_string}"

def analyze_image(image_path, prompt):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    
    image_data = image_to_base64(image_path)
    
    # Call the visual agent API
    response = Application.call(
        api_key=TONYI_key,
        app_id=Online_Iamge_ID,
        prompt=prompt,
        image_list=[image_data]  # Use the local image in Base64 format
    )
    
    return response

    
# Online agent interface
def Car_Tongyi_Image_Agent(PROMPT = 'Online wrapped agent'):
    IMAGE_PATH = "./AI_CarAgent/rec.jpg"  # Local image path
    try:
        response = analyze_image(IMAGE_PATH, PROMPT)
        
        if response.status_code != HTTPStatus.OK:
            print(f"Request failed (request_id={response.request_id})")
            print(f"Error code: {response.status_code}")
            print(f"Error message: {response.message}")
            print("Reference: https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
        else:           
            # agent_plan_execute = eval(response.output.text)
            # print(agent_plan_execute['response'])
            #print(response.output.text)
            return response.output.text
        
    except FileNotFoundError as e:
        print(f"Error: {str(e)}")
        
    except Exception as e:
        print(f"Agent information error: {str(e)}")
        

