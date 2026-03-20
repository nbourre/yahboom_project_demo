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
from subprocess import Popen


current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from API_KEY import *



STATUS_FIRST_FRAME = 0  # First-frame identifier
STATUS_CONTINUE_FRAME = 1  # Middle-frame identifier
STATUS_LAST_FRAME = 2  # Last-frame identifier

wsParam = ''

class Ws_Param(object):
    # Initialization
    def __init__(self, APPID, APIKey, APISecret, Text):
        self.APPID = APPID
        self.APIKey = APIKey
        self.APISecret = APISecret
        self.Text = Text

        # Common parameters
        self.CommonArgs = {"app_id": self.APPID}
        # Business parameters (business); see official docs for more options
        self.BusinessArgs = {"aue": "lame", "sfl":1,"auf": "audio/L16;rate=16000", "vcn": "xiaoyan", "tte": "utf8"}
        self.Data = {"status": 2, "text": str(base64.b64encode(self.Text.encode('utf-8')), "UTF8")}
        # For some low-resource languages, use UTF-16LE encoding as below
        #self.Data = {"status": 2, "text": str(base64.b64encode(self.Text.encode('utf-16')), "UTF8")}

    # Generate URL
    def create_url(self):
        url = 'wss://tts-api.xfyun.cn/v2/tts'
        # Generate timestamp in RFC1123 format
        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))

        # Build signature string
        signature_origin = "host: " + "ws-api.xfyun.cn" + "\n"
        signature_origin += "date: " + date + "\n"
        signature_origin += "GET " + "/v2/tts " + "HTTP/1.1"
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
        # 此处打印出建立连接时候的url,参考本demo的时候可取消上方打印的注释，比对相同参数时生成的url与自己代码生成的url是否一致
        # print('websocket url :', url)
        return url

def on_message(ws, message):
    try:
        message =json.loads(message)
        code = message["code"]
        sid = message["sid"]
        audio = message["data"]["audio"]
        audio = base64.b64decode(audio)
        status = message["data"]["status"]
        #print(message)
        if status == 2:
            #print("ws is closed")
            ws.close()
        if code != 0:
            errMsg = message["message"]
            print("sid:%s call error:%s code is:%s" % (sid, errMsg, code))
        else:
            with open('./Car_Choreography/answer.mp3', 'ab') as f:
                f.write(audio)
                #print("iconm")

    except Exception as e:
        print("receive msg,but parse exception:", e)



# Handle websocket errors
def on_error(ws, error):
    print("### error:", error)


# Handle websocket close
def on_close(ws):
    print("### closed ###")


# Handle websocket connection established
def on_open(ws):
    def run(*args):
        d = {"common": wsParam.CommonArgs,
             "business": wsParam.BusinessArgs,
             "data": wsParam.Data,
             }
        d = json.dumps(d)
        #print("------>开始发送文本数据")
        ws.send(d)
        if os.path.exists('./Car_Choreography/answer.mp3'):
            os.remove('./Car_Choreography/answer.mp3')

    thread.start_new_thread(run, ())

import subprocess
def is_mplayer_playing():
    # 检查mplayer进程是否存在
    try:
        # 使用pgrep查找mplayer进程
        result = subprocess.check_output(['pgrep', '-l', 'mplayer'])
        if not result:
            return False
        return True
    except subprocess.CalledProcessError:
        return False

def Car_Xinghou_speaktts(context="这个是合成音频程序"):
    global wsParam
    # Fill in the correct credentials here for testing
    wsParam = Ws_Param(APPID=XINGHOU_APPID,
                       APISecret=XINGHOU_APISecret,
                       APIKey=XINGHOU_KEY,
                       Text=context)
    websocket.enableTrace(False)
    wsUrl = wsParam.create_url()
    ws = websocket.WebSocketApp(wsUrl, on_message=on_message, on_error=on_error, on_close=on_close)
    ws.on_open = on_open
    ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE})

    # Play audio
    #proc = Popen("mplayer ./Car_Choreography/answer.mp3 < /dev/null > /dev/null 2>1 &", shell=True)#sudo 
    #proc.wait()
    while is_mplayer_playing():#等待播放完成
        pass
    os.system('mplayer ./Car_Choreography/answer.mp3 < /dev/null > /dev/null 2>1 &')
    time.sleep(0.5)

#Car_Xinghou_speaktts("没有检测到障碍物")