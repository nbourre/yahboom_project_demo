import requests
import json,os
import mimetypes


api_key = "app-iTlHn9ETR4LqqVFBBbAMZkum" # API key
base_url = "http://localhost" 
user_id = "abc-123" # User identifier
image_path = "./AI_CarAgent_en/rec.jpg" #Image path


def upload_image():
    url = f"{base_url}/v1/files/upload"
    # Determine file type
    filename = os.path.basename(image_path)
    file_extension = os.path.splitext(filename)[1].lower().lstrip('.')
    mime_type = mimetypes.guess_type(image_path)[0] or "application/octet-stream"

    # Supported image type mapping
    image_types = {
        'png': 'image/png',
        'jpeg': 'image/jpeg',
        'jpg': 'image/jpeg',
        'webp': 'image/webp',
        'gif': 'image/gif'
    }

    # Verify that the image type is supported
    if file_extension not in image_types:
        raise ValueError(f"Unsupported image type: {file_extension}. Only supported: png, jpeg, jpg, webp, gif")

    # Set the correct MIME type
    if mime_type != image_types[file_extension]:
        mime_type = image_types[file_extension]

    # Prepare request headers
    headers = {
        "Authorization": f"Bearer {api_key}"
    }
 
    # Prepare form data
    files = {
        'file': (filename, open(image_path, 'rb'), mime_type)
    }

    data = {
        'user': user_id
    }

    try:
        response = requests.post(url, headers=headers, files=files, data=data)
        
        # Check response
        if response.status_code in (200, 201):
            result = response.json()
            print("File uploaded successfully!")
            # print(f"File ID: {result['id']}")
            # print(f"File name: {result['name']}")
            # print(f"File size: {result['size']} bytes")
            # print(f"MIME type: {result['mime_type']}")
            return result['id']  # Return the file ID for subsequent operations
        else:
            print(f"File upload failed, status code: {response.status_code}")
            print(f"error message: {response.text}")
            return None

    except Exception as e:
        print(f"Request error occurred: {e}")
        return None

    


 
def run_dify_workflow(strQ="Go forward for 3 seconds, describe what's in the picture?"): 
    
    file_id = upload_image()
    url = f"{base_url}/v1/chat-messages" 
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json;charset=UTF-8",
        "Accept-Charset": "UTF-8"
    }
 
    payload = {
        "inputs": {},
        "query":strQ,
        "response_mode": "blocking",
        "user": user_id,
        "files": [
        {
            "type": "image",
            "transfer_method": "local_file",
            "upload_file_id": file_id  # Use the uploaded file ID here
        }
    ]
    }
 
    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            stream=False  
        )
        #print(f"Request succeeded, status code: {response.status_code}")

        if response.status_code != 200:
            print(f"Request failed, status code: {response.status_code}")
            print(f"error: {response.text}")
            return

               
        if response.status_code == 200:
            answer = response.json()["answer"]
            #print(answer)
            if answer:
                return answer
            else:
                return ""
        else:  
            return 0
        

    except requests.exceptions.RequestException as e:
        print(f"error: {e}")
        
    except Exception as e:
        print(e)
        return 0

 
def Car_Agent_Plan_Image_Dify(qution):
    answer = run_dify_workflow(qution)
    answer = answer.replace('```','') 
    #answer = answer.replace(":",':') 
    answer = answer.replace('json','') 
    print(answer)
    return answer 