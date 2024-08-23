
# Benjamin Waters | CSM SALER Research |8/22/2024

from PipeManager2 import PipeManager, ValidateResponse
from TimestampPrint import timestamped_print, init_timestamp
from TracePage3 import TracePage
from BiasScanPage2 import BiasScanPage
from MenuBar3 import MenuManager, add_menu, add_button
import customtkinter as ctk
import numpy as np
import time
from tkinter import filedialog, messagebox
import os
import sys
import subprocess
import threading
import atexit

# these should never be changed unless you also want to rebuild SALERScope.exe
READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

# This is just a default, the program will try and if this fails it will ask the user to go find the executable
SALERScope_path = ".\\..\\Handel-Releases-1.2.17-BUILD-HERE\\scons-out\\rel-x86\\staging\\SALERScope.exe"

def launch_SALERscope(path):
    """
    Launches SALERScope.exe (C Backend) in a subprocess and redirects the output to pipes can be used in python process

    Returns:
        process (Popen[str]): the process running SALERScope, None if the launch failed
    """
    exe_path = path
    process = None
    while True:

        err = None

        if os.path.basename(exe_path) != "SALERScope.exe":
            err = f"{os.path.basename(exe_path)} is not SALERScope.exe"

        if not (os.path.isfile(exe_path) and os.access(exe_path, os.X_OK)):
            err = f"{exe_path} does not exist or is not executable"

        if err is None:
            # try to launch the process
            command = [exe_path]
            directory = os.path.dirname(exe_path)
            try:
                process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True)
                atexit.register(process.terminate)   # make sure the process closes when anything happens to main Todo unregister this while listmode is going
                print(f"Started process with PID: {process.pid}")
                return process     # exit the loop if it is all good
            except FileNotFoundError as e:
                err = f"{e}"
            except OSError as e:
                err = f"{e}"

        if err is not None:
            # communicate to the user that launching the executable failed or the file was bad, try to locate the exe
            messagebox.showerror("Failed to launch SALERScope.exe", err + f".\n Please try to"
                                                                          f" locate SALERScope.exe")
            temp_file = filedialog.askopenfilename(title="Locate SALERScope.exe",
                                                   filetypes=(("exe files", "*.exe"), ("All files", "*.*")))
            if temp_file == '':
                return None     # the user cancelled the operation, exit the loop
            exe_path = temp_file

def read_output(pipe, name):
    print("thread started")
    try:
        with pipe:
            for line in iter(pipe.readline, ''):
                if line:
                    print(f"[{name}] {line.strip()}", flush=True)
    except Exception as e:
        print(f"Error in {name}: {e}")


def validate_file(filepath, extension=None) -> (bool, str):
    """
    Validates if a file is exists, readable, and writable

    Args:
        filepath (str): filepath to be validated
        extension (str): the desired extension, ex: ".png", ".jpg", ".ini"

    Returns:
        True if the file is exists, readable, and writable, False, otherwise
    """

    _, file_extension = os.path.splitext(filepath)
    if extension is not None and file_extension != extension:
        err = f"File: {filepath} has the wrong extension ({extension})"
        return False, err
    elif not os.path.isfile(filepath):
        err = f"File: {filepath} is does not exist"
        timestamped_print(err)
        return False, err
    elif not os.access(filepath, os.R_OK):
        err = f"File: {filepath} is not readable"
        timestamped_print(err)
        return False, err
    elif not os.access(filepath, os.W_OK):
        err = f"File: {filepath} is not writable"
        timestamped_print(err)
        return False, err

    return True, "File is good"

class MainApp(ctk.CTk):

    def __init__(self, pipes: PipeManager, width=1600, height=800):
        super().__init__()
        self.pipes = pipes
        self.geometry(f"{width}x{height}")

        #
        self._active_config_file = None

        # menu bar
        self.top_menu = MenuManager(self)
        self.top_menu.pack(side='top', fill='x')

        self.file_menu = add_menu(self.top_menu.root, text='File')
        add_button(self.file_menu, text="Open Config", command=self.open_config)

        self.top_menu.draw_menus()

        # page frame
        self.page_frame = ctk.CTkFrame(self, border_width=0, corner_radius=0)
        self.page_frame.pack(side='top', fill='both', expand=True)
        self._active_page = None    # this will hold the widget in the page

        # page selector buttons:
        self.page_selection_frame = ctk.CTkFrame(self, border_width=0, corner_radius=0)
        self.page_selection_frame.pack(side='top', fill='x')

        self.trace_page_button = ctk.CTkButton(self.page_selection_frame, text='Trace Settings', command=self.open_trace_page)
        self.trace_page_button.pack(side='left')

        self.bias_page_button = ctk.CTkButton(self.page_selection_frame, text='Bias Settings', command=self.open_bias_page)
        self.bias_page_button.pack(side='left')


    def open_config(self, *args):
        run = True
        while run:
            filename = filedialog.askopenfilename(title="Load Configuration File",
                                                  filetypes=(("ini files", "*.ini"), ("All files", "*.*")))
            if filename == '':
                timestamped_print("<open_config>: No file was selected")
                return  # user canceled the operation so we kill the loop

            validation, message = validate_file(filename, extension=".ini")

            if validation:
                flag, err = self.try_initialize(filename)    # see if the backend likes the file
                if not flag:
                    self._active_config_file = filename
                    return  # the file is good so we will kill the loop
                else:
                    message = err

            # file is bad so, we ask the user to try again
            messagebox.showerror("Error Opening Config File", message)

    def try_initialize(self, filepath):
        if filepath:
            resp = self.pipes.init_handel_task_command(file_path=filepath)
            flag, err = ValidateResponse(resp, caller="<try_initialize>")
            return flag, err

    def open_trace_page(self, *args):
        if self._active_page is not None:
            self._active_page.destroy()      # todo somehow close the active page more gracefully with custom destroy handlers
                                            # also we need a solution to hide pages but not neccesarily kill them unless we want to manage all data outside as well

        self._active_page = TracePage(self.page_frame, self.pipes, num_detectors=1) # get this from config
        self._active_page.pack(side='top', anchor='nw', expand=True, fill='both')

    def open_bias_page(self, *args):
        if self._active_page is not None:
            self._active_page.destroy()      # todo somehow close the active page more gracefully with custom destroy handlers
                                            # also we need a solution to hide pages but not neccesarily kill them unless we want to manage all data outside as well

        self._active_page = BiasScanPage(self.page_frame)   # get this from config
        self._active_page.pack(side='top', anchor='nw', expand=True, fill='both')

def main():
    init_timestamp(1, 0)

    proc = launch_SALERscope(SALERScope_path)

    stdout_thread = threading.Thread(target=read_output, args=(proc.stdout, "SALERScope.exe Output"))
    stdout_thread.daemon = True
    stdout_thread.start()

    time.sleep(0.5)   # give the process time to launch

    pipes = PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    app = MainApp(pipes)
    app.mainloop()


if __name__ == "__main__":
    main()










