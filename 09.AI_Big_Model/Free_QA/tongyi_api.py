from openai import OpenAI
import os,sys,time,threading,requests

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *


messages = [
        {
            "role": "system",
            "content": """You are a general knowledge assistant. If the user says goodbye or wants to exit, you must say: Okay, goodbye. Call me again if you need me.""",
        }
    ]

assistant_output = "I am your everyday knowledge assistant. What can I help you with?"

def get_response(messages):
    client = OpenAI(
        api_key=TONYI_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    completion = client.chat.completions.create(model="qwen-plus", messages=messages)
    return completion

def New_session_init():
    global messages,assistant_output
    # Initialize a messages array
    messages = [
        {
            "role": "system",
            "content": """You are a general knowledge assistant. If the user says goodbye or wants to exit, you must say: Okay, goodbye. Call me again if you need me.""",
        }
    ]

    assistant_output = "I am your everyday knowledge assistant. What can I help you with?"
    #print(f"Model output: {assistant_output}\n")


def tongyi_QA_Model(user_input):
    global messages,assistant_output,new_speak
    
    if "Call me again if you need me" not in assistant_output:
        # Append the user question to the messages list
        messages.append({"role": "user", "content": user_input})
        assistant_output = get_response(messages).choices[0].message.content
        
        # Append the model reply to the messages list
        messages.append({"role": "assistant", "content": assistant_output})
        #print(f"Model output: {assistant_output}")
        
        
        if "Call me again if you need me" in assistant_output: # The output is refreshed before the next question
            #print("Clear conversation")
            exit = assistant_output  
            New_session_init()  
            return exit
        
        return assistant_output
      
      
        



#### English version without multi-turn dialogue
def tongyi_QA_Model_en(inputtext):
    client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=openAI_KEY,
    )

    completion = client.chat.completions.create(

    #model="google/gemini-2.5-pro-exp-03-25:free",
    model="qwen/qwen2.5-vl-32b-instruct:free",
    #model="meta-llama/llama-4-maverick:free",
    #model="nvidia/llama-3.1-nemotron-ultra-253b-v1:free",
    messages=[
        {
        "role": "user",
        "content": [
            {
            "type": "text",
            "text": inputtext
            }
        ]
        }
    ]
    )

    result = completion.choices[0].message.content
    #print(result)
    return result