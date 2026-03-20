import pyaudio,wave,random
import wave
import numpy as np
from scipy import fftpack
import os,time
from datetime import datetime
import os,sys
import librosa
import soundfile as sf
from scipy.signal import butter, filtfilt


SAVE_FILE = "./AI_CarAgent_en/myrec.wav"

# Recording parameters
# CHUNK = 1024
# FORMAT = pyaudio.paInt16
# CHANNELS = 1
# RATE = 16000
# RECORD_SECONDS = 600  # Maximum recording duration
# START_THRESHOLD = 100000  # Volume threshold for starting recording
# END_THRESHOLD = 40000  # Volume threshold for stopping recording
# ENDLAST = 30


# start_threshold = 60000
# end_threshold = 40000
# endlast = 10


# Keyword detection parameters
PLAY_COMMAND = "aplay"  

def calculate_volume(data):
    rt_data = np.frombuffer(data, dtype=np.int16)
    fft_temp_data = fftpack.fft(rt_data, rt_data.size, overwrite_x=True)
    fft_data = np.abs(fft_temp_data)[0: fft_temp_data.size // 2 + 1]
    return sum(fft_data) // len(fft_data)


# def start_recording(): 
#     p = pyaudio.PyAudio()
#     stream = p.open(format=FORMAT,
#                     channels=CHANNELS,
#                     rate=RATE,
#                     input=True,
#                     frames_per_buffer=CHUNK)

#     print("wait recording...")
#     frames = []
#     start_recording_flag = False
#     end_data_list = [0] * ENDLAST
#     pre_record_frames = []  # Pre-recording buffer
#     pre_record_length = int(RATE / CHUNK * 1)  # Pre-record 1 second
#     silence_duration = 0  # Silence duration
#     max_silence_duration = int(RATE / CHUNK * 4)  # Maximum allowed silence duration (4 seconds)
#     recording_start_time = None  # Recording start time
#     no_sound_timeout = int(RATE / CHUNK * 6)  # No-sound timeout (6 seconds)
#     no_sound_counter = 0  # No-sound counter
#     for i in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
#         data = stream.read(CHUNK)
#         volume = calculate_volume(data)
        
#         rt_data = np.frombuffer(data, dtype=np.int16)
#         fft_temp_data = fftpack.fft(rt_data, rt_data.size, overwrite_x=True)
#         fft_data = np.abs(fft_temp_data)[0:fft_temp_data.size // 2 + 1]
#         vol = sum(fft_data) // len(fft_data)
#         if not start_recording_flag:
#             pre_record_frames.append(data)  # Save into the pre-recording buffer
#             if len(pre_record_frames) > pre_record_length:
#                 pre_record_frames.pop(0)  # Keep the buffer size fixed
#             if volume > START_THRESHOLD:
#                 print("detected voice, start recording...")
#                 start_recording_flag = True
#                 recording_start_time = time.time()  # Record the start time
#                 frames.extend(pre_record_frames)  # Add pre-recorded audio to the final recording
#                 frames.append(data)
#                 no_sound_counter = 0  # Reset the no-sound counter
#             else:
#                 no_sound_counter += 1
#                 # End recording if no sound is detected within 6 seconds
#                 if no_sound_counter >= no_sound_timeout:
#                     print("No sound detected for 6 seconds, ending recording")
#                     break
#         else:
#             end_data_list.pop(0)
#             end_data_list.append(volume)
#             frames.append(data)

#             # Detect silence
#             if volume < END_THRESHOLD:
#                 silence_duration += 1
#             else:
#                 silence_duration = 0

#             # End recording if it exceeds 2 seconds without valid sound
#             if recording_start_time and (time.time() - recording_start_time) >= 2:
#                 if max(end_data_list) < START_THRESHOLD:
#                     print("No valid sound detected within 2 seconds, end recording")
#                     break

#     stream.stop_stream()
#     stream.close()
#     p.terminate()
#     wf = wave.open(SAVE_FILE, 'wb')
#     wf.setnchannels(CHANNELS)
#     wf.setsampwidth(p.get_sample_size(FORMAT))
#     wf.setframerate(RATE)
#     wf.writeframes(b''.join(frames))
#     wf.close()
#     print(f"The recording has been saved as: {SAVE_FILE}")



import threading
import time
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from mic_serial import SerialPort
#port_name = "/dev/ttyUSB0" # Serial port; adjust based on actual detected port
port_name = "/dev/myspeech"
serial_port = SerialPort(port=port_name, baudrate=115200)
serial_port.open()

receive_thread = threading.Thread(target=serial_port.receive_data)
receive_thread.daemon = True
receive_thread.start()

def detect_keyword():
    global serial_port
    serial_port.clean_asr()
    print("Waiting for keyword...")
    while True:
        if serial_port.xiaoya == True:
            now = datetime.now().strftime("%d.%b %Y %H:%M:%S")
            print(f"Keyword detected: {now}")
            serial_port.clean_asr()
            os.system(f"{PLAY_COMMAND} ./didi.wav")
            return True


def spectral_subtraction(y, sr, n_fft=2048, hop_length=512, noise_frames=10):
    """
    Spectral subtraction denoising
    y: input audio signal
    sr: sampling rate
    
    n_fft: FFT window size (usually a power of 2)
    Higher values improve frequency resolution but reduce time resolution.
    Frequency resolution formula: sampling_rate / n_fft
    
    hop_length: frame shift size
    It controls temporal resolution between adjacent frames.
    Usually set to n_fft/4 or n_fft/2.
    Frame duration formula: hop_length / sr
    
    noise_frames: number of frames used for noise estimation
    Noise duration = noise_frames * (hop_length / sr)
    
    """
    # STFT (short-time Fourier transform)
    stft = librosa.stft(y, n_fft=n_fft, hop_length=hop_length)
    magnitude, phase = librosa.magphase(stft)
    
    # Estimate noise spectrum using the first frames as reference
    noise_mag = np.mean(np.abs(stft[:, :noise_frames]), axis=1, keepdims=True)
    
    # Spectral subtraction
    magnitude_sub = np.maximum(magnitude - noise_mag, 0)
    
    # Reconstruct audio
    stft_clean = magnitude_sub * phase
    y_clean = librosa.istft(stft_clean, hop_length=hop_length)
    
    return y_clean

def amplify_audio_librosa(input_file, output_file, gain_factor=5.0):
    
    y1, sr = librosa.load(input_file, sr=None)
    y = spectral_subtraction(y1, sr)
    
    amplified = y * gain_factor
    amplified = np.clip(amplified, -1.0, 1.0)
    sf.write(output_file, amplified, sr)
    
    #print(f"Audio amplified by {gain_factor}x and saved to {output_file}")



quitmark = 0
automark = True 
def start_recording(timel = 3,save_file=SAVE_FILE):
    global automark,quitmark
    start_threshold = 3000 #30000
    end_threshold = 1500 #20000
    endlast = 15
    max_record_time = 8 
    
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    WAVE_OUTPUT_FILENAME = save_file 

    
    if automark:
        p = pyaudio.PyAudio()       
        stream_a = p.open(format=FORMAT,
                        channels=CHANNELS,
                        rate=RATE,
                        input=True,
                        frames_per_buffer=CHUNK)
        frames = []
        start_luyin = False
        break_luyin = False
        data_list =[0]*endlast
        sum_vol=0
        start_time = None

        while not break_luyin:
            if not automark or quitmark == 1:
                break

            data = stream_a.read(CHUNK, exception_on_overflow=False)
            rt_data = np.frombuffer(data, dtype=np.int16)
            fft_temp_data = fftpack.fft(rt_data, rt_data.size, overwrite_x=True)
            fft_data = np.abs(fft_temp_data)[0 : fft_temp_data.size // 2 + 1]
            vol = sum(fft_data) // len(fft_data)
            
            data_list.pop(0)
            data_list.append(vol)
            
            print(f"Current volume: {vol}, boot threshold: {start_threshold}, End threshold: {end_threshold}")
            
            if vol > start_threshold:
                sum_vol += 1
                if sum_vol == 1:
                    print("start recording")
                    start_luyin = True
                    start_time = time.time()
            
            if start_luyin:
                elapsed_time = time.time() - start_time
                
                if all(float(i) < end_threshold for i in data_list) or elapsed_time > max_record_time:
                    print("Recording ends: Low volume or recording time exceeds the limit")
                    break_luyin = True
                    frames = frames[:-5]
            
            if start_luyin:
                frames.append(data)
            print(start_threshold, vol)
        print("auto end")
        


    if quitmark==0:
        try:
            stream_a.stop_stream()
            stream_a.close()
        except:
            pass
        p.terminate()

        wf = wave.open(WAVE_OUTPUT_FILENAME, 'wb')  
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))
        wf.close()
        print(f"The recording has been saved as: {WAVE_OUTPUT_FILENAME}")
        
        #amplify_audio_librosa("./AI_CarAgent_en/myrec.wav", "./AI_CarAgent_en/myrec.wav",gain_factor=2.0) # Amplify the audio


    