import os,base64
from http import HTTPStatus
from dashscope import Application

import os,sys
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *



assistant_output = ''
Amessages = []

def New_session_agnet():
    global Amessages,assistant_output
    Amessages = []
    assistant_output = ''


def image_to_base64(image_path):
    """Convert a local image to a Base64-encoded string."""
    with open(image_path, 'rb') as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    
    # Infer the MIME type automatically from the file extension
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



def analyze_image(image_path,inputstr):
    
    global assistant_output,Amessages
    image_data = image_to_base64(image_path)
    
    
    if "有需要再找我喔" not in assistant_output:
        Amessages.append(
        {
            "role": "user","content": inputstr
        })
        
        #print(Amessages)
        
        response = Application.call(
            api_key=TONYI_key,
            app_id=Online_Iamge_ID,  # Replace with the actual application ID
            messages=Amessages,
            image_list=[image_data] # Use the local image in Base64 format
            ) 
        
        
        if response.status_code != HTTPStatus.OK:
            print(f"Request failed (request_id={response.request_id})")
            print(f"Error code: {response.status_code}")
            print(f"Error message: {response.message}")
            print("Reference: https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
            New_session_agnet()  # Clear session data
        else:           
            assistant_output = response.output.text
            if "有需要再找我喔" in assistant_output: # The response will be refreshed before the next question
                #print("Clear conversation")
                New_session_agnet() 
                return response
                
            Amessages.append({"role": "assistant", "content": assistant_output})
            return response
            

def Car_Tongyi_Image_Agent(PROMPT = 'Online wrapped agent'):
    IMAGE_PATH = "./AI_CarAgent/rec.jpg"  # Local image path
    
    try:
        response = analyze_image(IMAGE_PATH, PROMPT)
        
        if response.status_code != HTTPStatus.OK:
            print("Angent Fail!")
        else:           
            return response.output.text
        
    except FileNotFoundError as e:
        print(f"Error: {str(e)}")
        
    except Exception as e:
        print(f"Agent information error: {str(e)}")
    


# if __name__ == '__main__':
#     while 1:
#         inputstr = input("Please enter:")
#         bbb = Car_Tongyi_Image_Agent(inputstr)
#         print(bbb)