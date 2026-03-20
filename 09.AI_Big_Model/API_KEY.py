# Whether to use local data or online data for the agent. True: online, False: local
AI_Agent = False #The English version needs no attention

# Whether speech recognition and playback use the Tongyi Qianwen API
# False: use iFlytek recognition and synthesis (requires API access)
TTS_IAT_Tongyi = True   #The English version needs no attention


# Agent IDs, effective only when AI_Agent=True
#The English version needs no attention
Online_Action_ID = 'xxxxxxxxxxxx' # Action choreography agent ID
Online_Iamge_ID = 'xxxxxxxxxxxxxxxxxxxx' # Agent ID with image support

 
#### Domestic keys
# Effective when TTS_IAT_Tongyi == False
XINGHOU_APPID = 'xxxxxxxxxxxxxxx' # Fill in the Spark large model APPID
XINGHOU_APISecret = 'xxxxxxxxxxxxxxxx' # Fill in the Spark large model API secret
XINGHOU_KEY = "xxxxxxxxxxxxxxxxx" # Fill in the Spark large model API key



# Tongyi Qianwen
TONYI_key='xxxxx' # Fill in the Tongyi Qianwen API key

TONYI_API_IAT_MODEL='paraformer-realtime-v2' # Tongyi speech recognition model
TONYI_API_TTS_MODEL='qwen-tts' # Tongyi speech synthesis model

# Foreign Dify switch
DIFY_SWITCH = False

##### Foreign keys
# Registration address: https://openrouter.ai/
openAI_KEY = 'xxxx' # Fill in the OpenRouter API key

