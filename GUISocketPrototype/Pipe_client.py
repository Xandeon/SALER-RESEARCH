
# CHATGPT example

import os
import time

PIPE_NAME = r'\\.\pipe\SocketPipe'

def send_command(command):
    try:
        handle = os.open(PIPE_NAME, os.O_RDWR)
        os.write(handle, command.encode())
        
        response = os.read(handle, 1024)
        os.close(handle)
        return response.decode()
    except Exception as e:
        print(f"Error: {e}")

# Example usage
response = send_command("COMMAND_FROM_GUI")
print("Response from backend:", response)

