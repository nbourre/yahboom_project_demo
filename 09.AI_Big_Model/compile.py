"""
# file=input filename, cfile=output filename
# Copy compile.py into the project folder and replace the input and output filenames
# Run python3 compile.py in the terminal
"""
import py_compile
import os
py_compile.compile(file="speak_iat_en.py", cfile="speak_iat_en.pyc", optimize=-1)
py_compile.compile(file="tts_en.py", cfile="tts_en.pyc", optimize=-1)

#os.system("chmod +x add.pyc")
