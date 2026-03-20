# -*- coding:utf-8 -*-
# Speech recognition module

# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
import websocket
import datetime
import hashlib
import base64
import hmac
import json
from urllib.parse import urlencode
import time
import ssl
from wsgiref.handlers import format_date_time
from datetime import datetime
from time import mktime
import _thread as thread

import os,sys
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from API_KEY import *


xufei = ''
Ws_Param = ''

STATUS_FIRST_FRAME = 0  # First-frame identifier
STATUS_CONTINUE_FRAME = 1  # Middle-frame identifier
STATUS_LAST_FRAME = 2  # Last-frame identifier


class Ws_Param(object):
    # Initialization
    def __init__(self, APPID, APIKey, APISecret, AudioFile):
        self.APPID = APPID
        self.APIKey = APIKey
        self.APISecret = APISecret
        self.AudioFile = AudioFile

        # Common parameters
        self.CommonArgs = {"app_id": self.APPID}
        # Business parameters (business); see official docs for more options
        self.BusinessArgs = {"domain": "iat", "language": "zh_cn", "accent": "mandarin", "vinfo":1,"vad_eos":10000}

    # Generate URL
    def create_url(self):
        url = 'wss://ws-api.xfyun.cn/v2/iat'
        # Generate timestamp in RFC1123 format
        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))

        # Build signature string
        signature_origin = "host: " + "ws-api.xfyun.cn" + "\n"
        signature_origin += "date: " + date + "\n"
        signature_origin += "GET " + "/v2/iat " + "HTTP/1.1"
        # Encrypt with HMAC-SHA256
        signature_sha = hmac.new(self.APISecret.encode('utf-8'), signature_origin.encode('utf-8'),
                                 digestmod=hashlib.sha256).digest()
        signature_sha = base64.b64encode(signature_sha).decode(encoding='utf-8')

        authorization_origin = "api_key=\"%s\", algorithm=\"%s\", headers=\"%s\", signature=\"%s\"" % (
            self.APIKey, "hmac-sha256", "host date request-line", signature_sha)
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
        # Combine authentication parameters into a dictionary
        v = {
            "authorization": authorization,
            "date": date,
            "host": "ws-api.xfyun.cn"
        }
        # Build authentication parameters and generate URL
        url = url + '?' + urlencode(v)
        # print("date: ",date)
        # print("v: ",v)
        # Print the URL generated when the connection is established; when comparing with this demo, you can uncomment the line above and verify that the URL generated with the same parameters matches the one from your own code
        # print('websocket url :', url)
        return url


# Handle websocket messages
def on_message(ws, message):
    
    try:
        code = json.loads(message)["code"]
        sid = json.loads(message)["sid"]
        if code != 0:
            errMsg = json.loads(message)["message"]
            #print("sid:%s call error:%s code is:%s" % (sid, errMsg, code))

        else:
            data = json.loads(message)["data"]["result"]["ws"]
            # print(json.loads(message))
            result = ""
            for i in data:
                for w in i["cw"]:
                    result += w["w"]
            #print("sid:%s call success!,data is:%s" % (sid, json.dumps(data, ensure_ascii=False)))
            #print(result)

            global xufei
            xufei += result
            #print(xufei)
            #print(data)

    except Exception as e:
        print("receive msg,but parse exception:", e)



# Handle websocket errors
def on_error(ws, error):
    print("### error:", error)


# Handle websocket close
def on_close(ws,a,b):
    print("###speak iat closed ###")


# Handle websocket connection established
def on_open(ws):
    def run(*args):
        frameSize = 8000  # Audio size per frame
        intervel = 0.04  # Audio send interval (s)
        status = STATUS_FIRST_FRAME  # Audio frame status: first, middle, or last

        with open(wsParam.AudioFile, "rb") as fp:
            while True:
                buf = fp.read(frameSize)
                # End of file
                if not buf:
                    status = STATUS_LAST_FRAME
                # Handle first frame
                # Send first audio frame with business parameters
                # appid is required and only sent in the first frame
                if status == STATUS_FIRST_FRAME:

                    d = {"common": wsParam.CommonArgs,
                         "business": wsParam.BusinessArgs,
                         "data": {"status": 0, "format": "audio/L16;rate=16000",
                                  "audio": str(base64.b64encode(buf), 'utf-8'),
                                  "encoding": "raw"}}
                    d = json.dumps(d)
                    ws.send(d)
                    status = STATUS_CONTINUE_FRAME
                # Handle middle frame
                elif status == STATUS_CONTINUE_FRAME:
                    d = {"data": {"status": 1, "format": "audio/L16;rate=16000",
                                  "audio": str(base64.b64encode(buf), 'utf-8'),
                                  "encoding": "raw"}}
                    ws.send(json.dumps(d))
                # Handle last frame
                elif status == STATUS_LAST_FRAME:
                    d = {"data": {"status": 2, "format": "audio/L16;rate=16000",
                                  "audio": str(base64.b64encode(buf), 'utf-8'),
                                  "encoding": "raw"}}
                    ws.send(json.dumps(d))
                    time.sleep(1)
                    break
                # Simulate audio sampling interval
                time.sleep(intervel)
        ws.close()

    thread.start_new_thread(run, ())


# After recording, call this directly for recognition
def rec_wav_music():
    global xufei,wsParam
    xufei = ''
    #time1 = datetime.now()
    wsParam = Ws_Param(APPID=XINGHOU_APPID, 
                       APISecret=XINGHOU_APISecret,
                       APIKey=XINGHOU_KEY,
                       AudioFile=r'./recorded_audio.wav')
    websocket.enableTrace(False)
    wsUrl = wsParam.create_url()
    ws = websocket.WebSocketApp(wsUrl, on_message=on_message, on_error=on_error, on_close=on_close)
    ws.on_open = on_open
    ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE})
    #time2 = datetime.now()
    #print(time2-time1)
    #print(xufei)
    return xufei
