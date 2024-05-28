
import os
import sys
import atexit
import signal
import customtkinter as ctk


ctk.set_appearance_mode('Dark')
ctk.set_default_color_theme('blue')


PIPE_NAME = r'\\.\pipe\SocketPipe'

class PipeWrapper():
    def __init__(self, pipe_name):
        self.handle = None
        self.instance_pipe_name = pipe_name
        self.buffer_length = 1024
        self.connected = False

        self.try_connect()

    def try_connect(self):
        if not self.connected:
            try:
                self.handle = os.open(PIPE_NAME, os.O_RDWR)     # attempt pipe connection to server
                self.connected = True
                print("Connection Successful")
            except Exception as e:
                print(f"Error {e}")


    def write(self, command: str):
        if self.connected:
            try:
                os.write(self.handle, command.encode())
            except Exception as e:
                print(f"Error: {e}")
        else:
            print("PipeWrapper.write: pipe has not been connected")

    def read(self):
        if self.connected:
            try:
                response = os.read(self.handle, self.buffer_length)
                return response.decode()
            except Exception as e:
                print(f"Error: {e}")
        else:
            print("PipeWrapper.read: pipe has not been connected")

    def close(self):
        if self.connected:
            os.close(self.handle)
            self.connected = False
        else:
            print("PipeWrapper.close: pipe has not been connected")


# clean up functions
def cleanup():
    print("Cleaning Up")
    if pipe_manager:
        pipe_manager.close()

def signal_handler(sig, frame):
    cleanup()
    sys.exit(0)


pipe_manager = PipeWrapper(pipe_name=PIPE_NAME)


# Register cleanup function
atexit.register(cleanup)

# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def button1_command():
    pipe_manager.write("Button 1")
    response = pipe_manager.read()
    print(f'Pipe response: {response}')

def button2_command():
    pipe_manager.write("Button 2")
    response = pipe_manager.read()
    print(f'Pipe response: {response}')

def button3_command():
    pipe_manager.write("Button 3")
    response = pipe_manager.read()
    print(f'Pipe response: {response}')

def retry_connection():
    pipe_manager.try_connect()


if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry('300x50')
    root.title("Pipe Comm Test")

    mainframe = ctk.CTkFrame(root)
    mainframe.grid(row=0, column=0, sticky='nsew')

    button1 = ctk.CTkButton(mainframe, text='Button 1', width=50, height=25, command=button1_command)
    button1.grid(row=0, column=0, padx=2, pady=2, sticky='nw')

    button2 = ctk.CTkButton(mainframe, text='Button 2', width=50, height=25, command=button2_command)
    button2.grid(row=0, column=1, padx=2, pady=2, sticky='nw')

    button3 = ctk.CTkButton(mainframe, text='Button 3', width=50, height=25, command=button3_command)
    button3.grid(row=0, column=3, padx=2, pady=2, sticky='nw')

    button4 = ctk.CTkButton(mainframe, text='Reconnect', fg_color='red', width=50, height=25, command=retry_connection)
    button4.grid(row=0, column=4, padx=2, pady=2, sticky='nw')

    root.mainloop()






