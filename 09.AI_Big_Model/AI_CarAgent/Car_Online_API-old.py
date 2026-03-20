#pip install --upgrade spark_ai_python

import os,sys,base64
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *
from openai import OpenAI


# Base64 encoding format
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

def QwenVL_api_picture(PROMPT='Execution agent'):
    base64_image = encode_image("./AI_CarAgent/rec.jpg")
    client = OpenAI(
        # If no environment variable is configured, replace the next line with a Bailian API key such as api_key="sk-xxx"
        api_key= TONYI_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    completion = client.chat.completions.create(
        model="qwen-vl-max-2025-04-08",  #qwen-vl-max-latest
        messages=[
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
            }
        ],
    )
    #print(completion.model_dump_json())
    #print('Large model call succeeded!')
    result = completion.choices[0].message.content
    #print(result)

    return result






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
