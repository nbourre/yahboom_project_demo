import os,sys,base64
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *
from openai import OpenAI



def get_response(messages): #Execution-layer agent model
    MODEL='qwen-vl-max-2025-04-08'
    client = OpenAI(
        api_key=TONYI_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    completion = client.chat.completions.create(model=MODEL, messages=messages)
    return completion

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

messages = [
        {
            "role": "system",
            "content": """You are a Mecanum-wheel car assistant. If the user says goodbye or wants to exit, you must say: Okay, goodbye. Call me again if you need me.""",
        }
    ]

assistant_output = "xxx"

def New_session_init():
    global messages,assistant_output
    # Initialize a messages array
    messages = [
        {
            "role": "system",
            "content": """You are a Mecanum-wheel car assistant. If the user says goodbye or wants to exit, you must say: Okay, goodbye. Call me again if you need me.""",
        }
    ]

    assistant_output = "xxx"



def QwenVL_api_picture(PROMPT='Execution agent'):
    global messages,assistant_output,new_speak
    base64_image = encode_image("./AI_CarAgent/rec.jpg") #AI_CarAgent/
    
    if "Call me again if you need me" not in assistant_output:
        # Append the user question to the messages list
        messages.append(
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpg;base64,{base64_image}"}, 
                    },
                    {"type": "text", 
                     "text": PROMPT
                    },
                ],
            })
        assistant_output = get_response(messages).choices[0].message.content
        
        # Append the model reply to the messages list
        messages.append({"role": "assistant", "content": assistant_output})
        #print(f"Model output: {assistant_output}")
        #print("\n")
        
        if "Call me again if you need me" in assistant_output: # The output is refreshed before the next question
            #print("Clear conversation")
            exit = assistant_output  
            New_session_init()  
            return exit
        
        return assistant_output
      
      

       
def QwenVL_api_decision(PROMPT='Decision agent'):
    client = OpenAI(
        api_key=TONYI_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    completion = client.chat.completions.create(
        # Model list：https://help.aliyun.com/zh/model-studio/getting-started/models
        model="qwen-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": PROMPT},
        ],
    )
    #print(completion.model_dump_json())
    result = completion.choices[0].message.content
    #print(result)
    return result