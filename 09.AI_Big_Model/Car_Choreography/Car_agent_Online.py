import os
from http import HTTPStatus
from dashscope import Application

import os,sys
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *



def Car_tonyi_agent_online(angettext = 'Online agent'):
    response = Application.call(
        # If no environment variable is configured, replace the next line with a Bailian API key such as api_key="sk-xxx". Hardcoding API keys in production is not recommended because it increases leakage risk.
        api_key=TONYI_key,
        app_id=Online_Action_ID,# Replace with the actual application ID
        prompt= angettext)

    if response.status_code != HTTPStatus.OK:
        print(f'request_id={response.request_id}')
        print(f'code={response.status_code}')
        print(f'message={response.message}')
        print(f'Reference: https://help.aliyun.com/zh/model-studio/developer-reference/error-code')
        return ''
    else:
        #print(response.output.text) # Successful output
        return response.output.text