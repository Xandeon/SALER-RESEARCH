
#   File is dead // file is not DEAD!
# Benjamin Waters | CSM SALER Research | repurposeing this file 6/3/2024
#
#

# file officially does not work : 6/7/2024

import time
from TimestampPrint import *
from Pipewrapper1 import PipeWrapper
import customtkinter as ctk

ctk.set_appearance_mode('Dark')
ctk.set_default_color_theme('blue')

READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'    # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

pipe_manager = PipeWrapper(READ_PIPE_NAME, WRITE_PIPE_NAME)

def button1_command():
    timestamped_print(f'Writing to pipe')
    pipe_manager.write("Button 1")
    response = pipe_manager.read()
    timestamped_print(f'reading from pipe')
    timestamped_print(f'Pipe response: {response}')

def button2_command():
    timestamped_print(f'Writing to pipe')
    pipe_manager.write("Button 2")
    timestamped_print(f'reading from pipe')
    response = pipe_manager.read()
    timestamped_print(f'Pipe response: {response}')

def button3_command():
    timestamped_print(f'Writing to pipe')
    pipe_manager.write("Button 3")
    timestamped_print(f'reading from pipe')
    response = pipe_manager.read()
    timestamped_print(f'Pipe response: {response}')

def retry_connection():
    pipe_manager.try_reconnect()


if __name__ == "__main__":

    root = ctk.CTk()
    root.geometry('360x120')
    root.title("Pipe Comm Test")

    mainframe = ctk.CTkFrame(root)
    mainframe.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')

    button1 = ctk.CTkButton(mainframe, text='Button 1', width=100, height=40, command=button1_command)
    button1.grid(row=0, column=0, padx=5, pady=5)

    button2 = ctk.CTkButton(mainframe, text='Button 2', width=100, height=40, command=button2_command)
    button2.grid(row=0, column=1, padx=5, pady=5)

    button3 = ctk.CTkButton(mainframe, text='Button 3', width=100, height=40, command=button3_command)
    button3.grid(row=0, column=2, padx=5, pady=5)

    button4 = ctk.CTkButton(mainframe, text='Reconnect', fg_color='red', width=100, height=40, command=retry_connection)
    button4.grid(row=1, column=1, padx=5, pady=5)

    root.mainloop()






