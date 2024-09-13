
# Benjamin Waters | CSM SALER Research |8/22/2024
import queue

from API.PipeManager2 import PipeManager, ValidateResponse
from utils.TimestampPrint import timestamped_print, init_timestamp
from pages.TracePage3 import TracePage
from pages.BiasScanPage2 import BiasScanPage
from components.MenuBar3 import MenuManager, add_menu, add_button
import customtkinter as ctk
import numpy as np
import time
from tkinter import filedialog, messagebox
import os
import sys
import subprocess
import threading
import atexit
from components.ProcessWrapper import ProcessWrapper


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
            command = [".\\" + exe_path]
            directory = os.path.dirname(exe_path)
            try:
                process = subprocess.Popen(command,
                                           stdout=subprocess.PIPE,
                                           stderr=subprocess.STDOUT,
                                           bufsize=1,
                                           universal_newlines=True)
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
                exit(1)     # the user cancelled the operation, exit the loop
            exe_path = temp_file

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

    def __init__(self, pipes, c_stdout=None, py_stdout=None, width=1600, height=800):
        super().__init__()
        self.pipes = pipes
        self.c_stdout = c_stdout
        self.py_stdout = py_stdout
        self.geometry(f"{width}x{height}")
        self.title("SALERScope")

        #
        self._active_config_file = None

        # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-Menu Bar-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
        self.top_menu = MenuManager(self)
        self.top_menu.pack(side='top', fill='x')

        self.file_menu = add_menu(self.top_menu.root, text='File')
        add_button(self.file_menu, text="Open Config", command=self.open_config)

        add_button(self.file_menu, text="Start System", command=self.try_start_system)

        self.debug_menu = add_menu(self.top_menu.root, text='Debug')
        add_button(self.debug_menu, text="Open SALERScope Output", command=self.open_debug_window)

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

        self.listmode_page_button = ctk.CTkButton(self.page_selection_frame, text="Listmode Acquisition", command=self.open_listmode_page)
        self.listmode_page_button.pack(side='left')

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

    def try_start_system(self):
        """ tries to start the system, should be done after changing config """
        wrapper = ProcessWrapper(self, lambda: self.pipes.start_system_task_command(), loading_message="Starting System...")
        resp = wrapper.run_command()
        flag, err = ValidateResponse(resp, caller="<try_start_system>")
        return flag, err

    def open_trace_page(self, *args):
        if self._active_page is not None:
            self._active_page.destroy()

        self._active_page = TracePage(self.page_frame, self.pipes, num_detectors=1) # get this from config
        self._active_page.pack(side='top', anchor='nw', expand=True, fill='both')

    def open_bias_page(self, *args):
        if self._active_page is not None:
            self._active_page.destroy()

        self._active_page = BiasScanPage(self.page_frame)   # get this from config
        self._active_page.pack(side='top', anchor='nw', expand=True, fill='both')

    def open_listmode_page(self):
        if self._active_page is not None:
            self._active_page.destroy()

    def open_debug_window(self, *args):

        # Create the Toplevel window
        new_window = ctk.CTkToplevel()
        new_window.geometry("700x300")
        new_window.title("SALERScope Debug Output")
        new_window.wm_attributes('-topmost', True)

        # Text widget to display subprocess output
        text_widget1 = ctk.CTkTextbox(new_window)
        text_widget1.pack(expand=True, fill="both", padx=10, pady=10)

        def read_stdout(stream, text_widget):
            max_lines = 1000
            min_lines = 500

            num_lines = 1
            while True:
                output = stream.readline()
                if output:
                    text_widget.insert(ctk.END, output)
                    text_widget.see(ctk.END)
                    num_lines += 1

                    if num_lines > max_lines:
                        text_widget.delete(f"1.0", f"{num_lines - min_lines}.0")  # limit the number of lines
                        num_lines = min_lines
                else:
                    time.sleep(0.1)  # Sleep briefly to prevent busy-waiting

        # Start a thread to read the stdout stream
        threading.Thread(target=read_stdout, args=(self.c_stdout, text_widget1), daemon=True).start()


def test_command(dur, a, b):
    for i in range(dur):
        time.sleep(1)
        print(f"Hello + {i + 1}")
    return a + b

def main():
    init_timestamp(1, 0)

    proc = launch_SALERscope(SALERScope_path)

    # stdout_thread = threading.Thread(target=read_output, args=(proc.stdout, "SALERScope.exe Output"))
    # stdout_thread.daemon = True
    # stdout_thread.start()

    time.sleep(0.5)   # give the process time to launch

    pipes = PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    app = MainApp(pipes, c_stdout=proc.stdout)
    app.mainloop()


if __name__ == "__main__":
    main()









