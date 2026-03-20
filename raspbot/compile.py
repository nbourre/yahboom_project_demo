"""
# file=input file name, cfile=output file name
# Copy compile.py into the project folder and replace the input/output file names.
# Run: python3 compile.py
"""
import py_compile
import os
py_compile.compile(file="raspbot.py", cfile="raspbot.pyc", optimize=-1)

os.system("chmod +x raspbot.pyc")
