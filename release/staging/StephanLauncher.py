# Benjamin Waters | CSM SALER Research | 8/26/2024

import os
import sys
import subprocess
import hashlib
from tkinter import filedialog, messagebox
import customtkinter as ctk
import psutil

from PipeManager2 import PipeManager, ValidateResponse
import atexit
from utils.TimestampPrint import timestamped_print, init_timestamp
from components.ProcessWrapper import ProcessWrapper
import time
from components.LabelEntryLabel import LabelEntryLabelWidget
from components.GraphWidgets import DynamicGraphWidget
import threading
import numpy as np
import signal
from components.SliderEntry import SliderEntryWidget

# these should never be changed unless you also want to rebuild SALERScope.exe
READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

# This is just a default, the program will try and if this fails it will ask the user to go find the executable
SALERScope_exe = "SALERScope.exe"

script_dir = os.path.dirname(os.path.abspath(__file__)) # get the current directory for the script
SALERScope_path = os.path.join(script_dir, SALERScope_exe)

# known sha256 checksums for Listmode 11 firmwares
known_checksums = ["97e453b9678af6c0d6162183b4c53be6a31f14aeccd92f7d859b56fc16a8952f",  # stj_decimated0_45T.fdd
                   "f98ac32e808e99ff977d31cb3d0b79a437ab37eeb885efaf70dbf42033306c38",  # stj_decimated1_45T.fdd
                   "2d24a92061698ebcbe9970512582c322de3b1c535ea84fac8d2585d527d243ca"]  # stj_decimated2_45T.fdd

# known paths, todo include other decimations
dec_0 = os.path.join(script_dir, "LM11_Firmware", "stj_decimated0_45T.fdd")
dec_1 = os.path.join(script_dir, "LM11_Firmware", "stj_decimated1_45T.fdd")
dec_2 = os.path.join(script_dir, "LM11_Firmware", "stj_decimated2_45T.fdd")

known_firmware_paths = [dec_0, dec_1, dec_2]     # todo should add go find loop for this too                                            

ctk.set_appearance_mode("dark")

default_settings = [
    4096,  # trace length
    20,   # sampling interval (nanoseconds)
    512,  # ADC offset
    128,  # trigger position (ADC units), equal to _value_ * 16 (samples)
    0,    # pulser setting, disabled by default
]

def kill_process(pid):
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"Process with PID {pid} has been terminated.")
    except OSError as e:
        print(f"Error: {e}")

def launch_SALERscope(path):
    """
    Launches SALERScope.exe (C Backend) in a subprocess and redirects the output to pipes can be used in python process
    It ensure that the executable is at least called SALERScope.exe as using the checksum would be difficult as it
    constantly changes with any rebuild, such would require the build system to update this file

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
            command = f"start cmd /k {os.path.abspath(exe_path)}"
            try:

                process = subprocess.Popen(["cmd", "/c", command],
                                           creationflags=subprocess.CREATE_NEW_CONSOLE,
                                           stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE)

                process.wait(timeout=20)

                print("Started")

                ss_pid = None
                cmd_pid = None

                while (ss_pid is None) or (cmd_pid is None):
                    # iterate over processes until it finds SALERscope
                    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                        cmdline = proc.info['cmdline']
                        if cmdline and os.path.abspath(exe_path) in cmdline:
                            print(f"{proc.info['name']}, {proc.info['pid']}")
                            if proc.info['name'] == "SALERScope.exe":
                                print("Found SALERSCope.exe Process")
                                ss_pid = proc.info['pid']
                            if proc.info['name'] == "cmd.exe":
                                print("Found CMD Process")
                                cmd_pid = proc.info['pid']

                atexit.register(lambda: kill_process(ss_pid))  # make sure the process closes when anything main does
                atexit.register(lambda: kill_process(cmd_pid))  # make sure the process closes when anything main does
                print(f"Started SALERScope.exe Successfully")
                return process, ss_pid, cmd_pid, exe_path  # exit the loop if it is all good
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
                messagebox.showinfo("Operation Cancelled", "Closing Launcher")
                exit(1)  # the user cancelled the operation, exit the loop
            exe_path = temp_file

def validate_bad_basedirs(dirpath, bad_dirs=None) -> (bool, str):
    """
    Validates if the base directory name of the given path is not in a list of common folders.

    Args:
        dirpath (str): Directory path to be validated.
        bad_basedirs (list): List of directory names considered invalid (e.g., "Desktop", "Documents", "Downloads").

    Returns:
        (bool, str): True if the base directory name is not in the list of common folders; False otherwise,
                     along with an error message if validation fails.
    """
    if bad_dirs is None:
        bad_dirs = [
            "Desktop",
            "Documents",
            "Downloads",
            "Music",
            "Pictures",
            "Videos",
            "Temp",  # C:\Windows\Temp or %TEMP%
            "Windows",  # C:\Windows
            "Program Files",  # C:\Program Files
            "Program Files (x86)",  # C:\Program Files (x86)
            "System32",  # C:\Windows\System32
            "AppData",  # C:\Users\Username\AppData
            "Public",  # C:\Users\Public
            "OneDrive"  # C:\Users\Username\OneDrive
        ]

    # Normalize the path and extract the base directory name
    base_name = os.path.basename(os.path.normpath(dirpath))

    if base_name in bad_dirs:
        err = f"The base directory '{base_name}' is in the list of common folders and is not allowed"
        return False, err

    return True, f"The base directory '{base_name}' is valid"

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

def validate_directory(dirpath) -> (bool, str):
    """
    Validates if a directory exists, is readable, and writable

    Args:
        dirpath (str): Directory path to be validated

    Returns:
        (bool, str): True if the directory exists, is readable, and writable; False otherwise,
                     along with an error message if validation fails.
    """

    if not os.path.isdir(dirpath):
        err = f"Directory: {dirpath} does not exist"
        return False, err
    elif not os.access(dirpath, os.R_OK):
        err = f"Directory: {dirpath} is not readable"
        return False, err
    elif not os.access(dirpath, os.W_OK):
        err = f"Directory: {dirpath} is not writable"
        return False, err

    return True, "Directory is good"

def calculate_checksum(file_path, algorithm='sha256'):
    # create a hash object based on the selected algorithm
    hash_func = hashlib.new(algorithm)

    try:
        with open(file_path, 'rb') as file:  # read the file
            while chunk := file.read(8192):
                hash_func.update(chunk)
    except (FileNotFoundError, IOError, Exception) as e:
        timestamped_print(f"There was an error checking the file checksum: {e}")

    return hash_func.hexdigest()  # return the checksum as a hexadecimal string

def compare_checksum(filepath):
    checksum = calculate_checksum(filepath, 'sha256')
    if checksum:
        if checksum in known_checksums:
            return True  # true = good
        else:
            return False  # bad = false

def get_firmware_path(config_path):
    """
    Extracts the firmware file path from a configuration file.

    This function reads through a specified configuration file to locate the section
    labeled "[firmware definitions]". Within this section, it searches for a line
    that starts with "filename =" to extract the firmware file path. The function
    returns the file path if found; otherwise, it returns None.

    Args:
        config_path (str): The path to the configuration file.

    Returns:
        str or None: The firmware file path if found; None if the file path
                     could not be found or an error occurred.

    Logs:
        An error message is logged if the configuration file cannot be found, read,
        or processed due to any other unexpected errors.
    """
    section_header = "[firmware definitions]"
    filename = None
    inside_section = False

    try:

        with open(config_path, 'r') as file:  # check for the correct firmware
            for line in file:
                line = line.strip()
                if line == section_header:  # look for "[firmware definitions]"
                    inside_section = True
                elif inside_section:
                    if line.startswith("filename ="):
                        filename = line.split('=', 1)[1].strip()
                        break
                    elif line.startswith("END"):
                        inside_section = False

    except (FileNotFoundError, IOError, Exception) as e:
        timestamped_print(f"There was an error getting the firmware filepath from the configuration file: {e}")

    if filename:
        timestamped_print(f'Found filename: {filename}')
        return filename
    else:
        return None

def modify_firmware_path(config_path, new_path):
    """
    Modifies the firmware file path in a configuration file.

    This function searches for the section labeled "[firmware definitions]" in a
    specified configuration file. Within this section, it locates the line that
    starts with "filename =" and updates the firmware file path to the new path
    provided. The function returns a boolean indicating whether the modification
    was successful.

    Args:
        config_path (str): The path to the configuration file.
        new_path (str): The new firmware file path to replace the existing one.

    Returns:
        bool: True if the firmware file path was successfully modified; False if no changes were made.

    Logs:
        - An error message is logged if the configuration file cannot be found, read,
          or written to due to any unexpected errors.
        - A confirmation message is logged if the firmware file path is successfully modified.
        - A message is logged if no changes were made (e.g., if the filename was not found).
    """
    section_header = "[firmware definitions]"
    inside_section = False
    modified = False


    try:
        with open(config_path, 'r') as file:
            lines = file.readlines()

        with open(config_path, 'w') as file:  # check for the correct firmware
            for line in lines:
                stripped = line.strip()
                if stripped == section_header:  # look for "[firmware definitions]"
                    inside_section = True
                elif inside_section:
                    if stripped.startswith("filename ="):
                        abs_path = os.path.abspath(new_path)
                        line = f"filename = {abs_path}\n"
                        modified = True
                    elif line.startswith("END"):
                        inside_section = False
                file.write(line)

    except (FileNotFoundError, IOError, Exception) as e:
        timestamped_print(f"There was an error modifying the firmware filepath in the configuration file: {e}")

    if modified:
        timestamped_print(f'Firmware filename modified to: {os.path.abspath(new_path)}')
    else:
        timestamped_print("No changes made")

    return modified

def get_num_modules(config_path):
    mods = 0
    try:
        with open(config_path, 'r') as file:
            lines = iter(file.readlines())

            for i in range(10):
                sp = next(lines).split('=')
                if sp[0].strip() == 'number_of_channels':
                    mods = int(int(sp[1]) / 32)
                    print(mods)
                    return mods
                
    except (FileNotFoundError, IOError, Exception) as e:
        timestamped_print(f"There was an error modifying the firmware filepath in the configuration file: {e}")
        return 0
    return mods

class StephanLauncher(ctk.CTk):
    def __init__(self, pipes, conf_file=None, ss_path=None, ss_pid=None, cmd_pid=None, num_modules=1):
        super().__init__()
        self.title("StephanLauncher: Listmode 11 Acquisition")
        self.pipes = pipes
        self.conf_file = conf_file
        self.ss_path = ss_path  # Good known path for SALERScope.exe
        self.ss_pid = ss_pid   # SALERScope process
        self.cmd_pid = cmd_pid

        # todo check this value
        self.num_modules = num_modules


        # recovery flag
        self.start_recovery = threading.Event()
        self.reset_watcher = threading.Event()

        self._trace_length = default_settings[0]
        self._sampling_interval = default_settings[1]
        self._adc_offset = default_settings[2]
        self._trigger_position = default_settings[3]
        self._output_folder = None
        self._traces = []
        self._listmode_running = False

        self.options_frame = ctk.CTkFrame(self)
        self.options_frame.pack()

        self.trace_length_label = ctk.CTkLabel(self.options_frame, text="Trace Length")
        self.trace_length_label.pack(side='left', anchor='nw', padx=(1, 1))
        self.trace_length_options = ctk.CTkOptionMenu(self.options_frame,
                                                      values=['128', '256', '1024', '2048', '4096', '8192'],
                                                      width=60,
                                                      height=25,
                                                      anchor='w',
                                                      command=self.update_trace_length)
        self.trace_length_options.pack(side='left', padx=(1, 1))
        self.trace_length_options.set('4096')

        self.sampling_interval_lel = LabelEntryLabelWidget(self.options_frame, "| Sampling Interval", "ns",
                                                           def_value=20.0, min_value=20, max_value=100000000,
                                                           step_size=20,
                                                           global_padding=1,
                                                           entry_width=80,
                                                           command=self.update_sampling_interval)
        self.sampling_interval_lel.pack(side='left', anchor='w', padx=(1, 1))

        self.offset_lel = LabelEntryLabelWidget(self.options_frame, " | Offset:", 'units',
                                                def_value=512.0,
                                                min_value=128,
                                                max_value=3968,
                                                step_size=64,
                                                entry_width=60,
                                                command=self.update_offset)
        self.offset_lel.pack(side='left', anchor='w', padx=(1, 1))

        self.output_frame = ctk.CTkFrame(self)
        self.output_frame.pack(anchor='w', fill='x')

        self.select_output_folder = ctk.CTkButton(self.output_frame, text="Select Output Folder:",
                                                  width=60,
                                                  height=25,
                                                  command=self.open_output_folder)
        self.select_output_folder.pack(side='left', padx=(1, 1))

        self.output_folder_label = ctk.CTkLabel(self.output_frame, text='')
        self.output_folder_label.pack(side='left', padx=(1, 1))

        self.preview_button = ctk.CTkButton(self.options_frame, text="Preview Output",
                                            width=80,
                                            height=25,
                                            command=self.capture_trace)
        self.preview_button.pack(side='left', anchor='w', padx=(1, 1))

        self.start_listmode_button = ctk.CTkButton(self.options_frame, text="Start Listmode",
                                                   width=80,
                                                   height=25,
                                                   command=self.start_listmode)
        self.start_listmode_button.pack(side='left', anchor='w', padx=(1, 1))

        self.stop_listmode_button = ctk.CTkButton(self.options_frame, text="Stop Listmode",
                                                  width=80,
                                                  height=25,
                                                  command=self.stop_listmode)
        self.stop_listmode_button.pack(side='left', anchor='w', padx=(1, 1))

        self.graph = DynamicGraphWidget(self, figsize=(6, 3), title='Preview')
        self.graph.pack(expand=True, fill='both', pady=(2, 2), padx=(2, 2))
        self.graph.ax.set_xlabel("")
        self.graph.ax.set_ylabel("")
        self.graph.ax.set_xlim((0, self._trace_length))

        self.trigger_line = self.graph.ax.axvline(self._trigger_position * 16, color='red', alpha=0.8, linewidth=1)
        self.graph.canvas.draw_idle()

        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.pack(anchor='nw', padx=(1, 1), fill='y', expand=True)

        self.pulser = ctk.CTkSwitch(self.bottom_frame, text="Pulser", command=self.toggle_pulser)
        self.pulser.pack(side='left', anchor='nw', padx=(1, 1), pady=5)

        self.trigger_position_label = ctk.CTkLabel(self.bottom_frame, text="Trigger Position")
        self.trigger_position_label.pack(side='left', padx=(5, 1))

        self.trigger_position_slider = SliderEntryWidget(self.bottom_frame,
                                                         slider_width=150,
                                                         slider_default=self._trigger_position * 16,
                                                         slider_from=0,
                                                         slider_to=(self._trace_length - 16),
                                                         slider_step_size=16,
                                                         entry_width=60,
                                                         command=self.update_trigger_position,
                                                         release_command=self.update_trigger_position_backend)
        self.trigger_position_slider.pack(side='left', padx=(1, 1))

        self.run_active_label = ctk.CTkRadioButton(self,
                                                   text="Listmode off",
                                                   border_width_unchecked=2,
                                                   border_width_checked=12,
                                                   fg_color="red",
                                                   border_color="grey30",
                                                   state='disabled',
                                                   text_color_disabled="grey90",
                                                   )
        self.run_active_label.pack(side='right', anchor='e', padx=(1, 1))

        # start the thread that watches SALERscope
        self.watcher = threading.Thread(target=self.watch_process, daemon=True).start()
        self.reset_watcher.set() # needs to run 1 time
        self.reco = threading.Thread(target=self.recovery_thread, daemon=True).start()

    def print_settings(self):
        print(f"Trace length: {self._trace_length}\n"
              f"Sampling Interval: {self._sampling_interval}\n"
              f"ADC Offset: {self._adc_offset}\n"
              f"Trigger Position: {self._trigger_position}\n")

    def update_trigger_position(self, *args):
        # purely visual, does not update backend until the slider is released
        # slider method

        temp_value = int(args[0])

        if temp_value == self._trigger_position:
            return

        timestamped_print(f'<update_trigger_position> frontend: Trigger Position Changed to: {temp_value}')

        # update trigger position line
        self.trigger_line.set_xdata([temp_value, temp_value])
        self.graph.canvas.draw_idle()

    def update_trigger_position_backend(self, *args):

        if self.is_running_message():   # check that the run is off
            self.trigger_position_slider.set(self._trigger_position * 16) # reset gui
            self.trigger_line.set_xdata([self._trigger_position * 16, self._trigger_position * 16])
            self.graph.canvas.draw_idle()
            return

        # updates when slider is released
        temp_value = int(args[0]) // 16  # handel needs this in adc units
        timestamped_print(
            f"<update_trigger_position_backend>: Attempting to update trigger position to: {temp_value * 16} (adc_units)")

        if temp_value == self._trigger_position:
            return  # value not changed

        try:
            resp = self.pipes.set_acquisition_value_task_command(-1, "trace_trigger_position", value=temp_value)
            reset_flag, err = ValidateResponse(resp, "<update_trigger_position_backend>")
            if reset_flag:
                self.trigger_position_slider.set(self._trigger_position * 16)
                self.trigger_line.set_xdata([self._trigger_position * 16, self._trigger_position * 16])
                self.graph.canvas.draw_idle()
                messagebox.showerror("Issue Communicating with Backend",
                                    f"SALERScope Error {err}")

        except Exception as e:
            timestamped_print(f"<update_trigger_position_backend>: error communicating with backend {e}")
            messagebox.showerror("Issue Communicating with Backend",
                                 f"<update_trigger_position_backend>: Error communicating with backend: {e}")
            return

        timestamped_print(
            f"<update_trigger_position_backend>: successfully updated trigger position to: {temp_value} (adc_units)")
        self._trigger_position = temp_value

    def update_trace_length(self, value: str):

        if self.is_running_message():   # check that the run is off
            self.trace_length_options.set(self._trace_length.__str__()) # reset gui
            return

        # try backend:
        temp_value = int(value)

        if temp_value == self._trace_length:
            return  # value the same as before

        timestamped_print(f"<update_trace_length>: Attempting to set parameter TRACELEN to {value}")

        try:
            for module in range(self.num_modules):
                resp = self.pipes.set_parameter_value_task(detChan=module*32, name="TRACELEN", value=temp_value)
                reset_flag, err = ValidateResponse(resp, "<update_trace_len>")
                if reset_flag:
                    self.trace_length_options.set(self._trace_length.__str__())
                    messagebox.showerror("Issue Communicating with Backend",
                                        f"SALERScope Error {err}")
                    return
        except Exception as e:
            messagebox.showerror("Issue Communicating with Backend",
                                 f"<update_trace_length>: Error communicating with backend: {e}")
            timestamped_print(f"<update_trace_length>: Error communicating with backend: {e}")
            return

        # update frontend if response worked
        timestamped_print(f'<update_trace_length> backend: Successfully set trace length to value: {temp_value}')
        self._trace_length = int(temp_value)

        if self._trigger_position * 16 > self._trace_length:
            self._trigger_position = (self._trace_length // 16) * 2

        # update slider attributes
        self.trigger_position_slider.configure_slider(to=(self._trace_length - 16),
                                                      number_of_steps=int(self._trace_length / 16))
        self.trigger_position_slider.set(self._trigger_position * 16)

        self.trigger_position_slider.do_release_command()  # update trigger position slider

        # update trigger position line
        self.trigger_line.set_xdata([self._trigger_position * 16, self._trigger_position * 16])
        self.graph.canvas.draw_idle()


        self.print_settings()

    def update_sampling_interval(self, *args):

        if self.is_running_message():   # check that the run is off
            return

        self._sampling_interval = self.sampling_interval_lel.get_numeric_var()
        self.print_settings()

    def update_offset(self, *args):

        if self.is_running_message():   # check that the run is off
            self.offset_lel.set_numeric_var(self._adc_offset.__str__()) # reset gui
            return

        temp_value = self.offset_lel.get_numeric_var()

        if temp_value == self._adc_offset:
            return  # value is the same as before

        timestamped_print(f'<update_offset>: Attempting to set offset to {temp_value}')

        try:
            for module in range(self.num_modules):
                resp = self.pipes.adjust_offset_task_command(detChan=module*32, offset=temp_value)
                reset_flag, err = ValidateResponse(resp, "<update_offset>")
                if reset_flag:
                    self.offset_lel.set_numeric_var(self._adc_offset.__str__())
                    messagebox.showerror("Issue Communicating with Backend",
                                        f"SALERScope Error {err}")
                    return
        except Exception as e:
            timestamped_print(f"<update_offset>: error communicating with backend {e}")
            messagebox.showerror("Issue Communicating with Backend",
                                 f"<update_offset>: Error communicating with backend: {e}")
            return

        timestamped_print(f"<update_offset>: backend successfully updated the offset to {temp_value} ")
        # update the frontend
        self._adc_offset = temp_value
        self.print_settings()

    def open_output_folder(self):

        if self.is_running_message():   # check that the run is off
            return

        while True:
            folder = filedialog.askdirectory(title="Select Output folder")
            if folder == '':
                timestamped_print("No output folder chosen")
                return

            validation1, message1 = validate_directory(folder)
            validation2, message2 = validate_bad_basedirs(folder)

            if validation1 and validation2:
                self._output_folder = folder
                self.output_folder_label.configure(text=folder)
                return  # exit the loop
            elif not validation1:
                messagebox.showerror("Directory Error", message1 + ". Please try again")
            elif not validation2:
                messagebox.showerror("Directory Error", message2 + ". Please try again")

    def capture_trace(self):

        if self.is_running_message():   # check that the run is off
            return

        self._traces = []
        timestamped_print("<capture_trace> frontend: running trace task")
        for module in range(self.num_modules):
            try:
                print(f"Captureing trace on module {module}")
                resp = self.pipes.trace_task_command(detChan=module*32, sampling_interval=int(self._sampling_interval))
                reset_flag, err = ValidateResponse(resp, "<capture_trace")
                if reset_flag:
                    messagebox.showerror("Issue Communicating with Backend",
                                        f"SALERScope Error {err}")
                    return
            except Exception as e:
                timestamped_print(f"<capture_trace>: error communicating with backend: {e}")
                messagebox.showerror("Issue Communicating with Backend",
                                    f"<capture_trace>: Error communicating with backend: {e}")
                return

            self._traces.extend(resp.traces)
        
        self.update_graph_lines()
        
    def update_graph_lines(self, *args):

        if self._traces is not None:

            new_lines = self._traces
            domain = np.arange(1, len(new_lines[0]) + 1)

            self.graph.clear_lines()

            # draw lines
            for line in new_lines:
                self.graph.add_line(domain, line, linewidth=0.5)

            self.graph.plot_update()
            self.graph.canvas.draw_idle()

    def start_listmode(self):
        if self._listmode_running:
            messagebox.showinfo("Notice", "Listmode is Already Running!")
            return

        if self.pulser.get():
            result = messagebox.askyesno("Notice", "The pulser is still on, please disable if you are taking real data. "
                                          "Would you like to continue with the pulser?")
            if not result:
                return

        if self._output_folder is not None:

            try:
                resp = self.pipes.listmode_start_task_command(mode=1,
                                                              num_modules=self.num_modules,
                                                              folder_path=self._output_folder)
                reset_flag, err = ValidateResponse(resp, "<start_listmode")
                if reset_flag:
                    messagebox.showerror("Issue Communicating with Backend",
                                         f"SALERScope Error {err}")
                    return
            except Exception as e:
                timestamped_print(f"<start_listmode>: error communicating with backend: {e}")
                messagebox.showerror("Issue Communicating with Backend",
                                     f"<start_listmode>: Error communicating with backend: {e}")
                return
            self._listmode_running = True

            # set the notifier
            self.run_active_label.select()
            self.run_active_label.configure(text="Listmode On")
        else:
            messagebox.showwarning("Warning", "You must choose an output folder")
            self.open_output_folder()

    def stop_listmode(self):
        if self._listmode_running:
            try:
                resp = self.pipes.listmode_stop_task_command()
                reset_flag, err = ValidateResponse(resp, "<stop_listmode")
                if reset_flag:
                    messagebox.showerror("Issue Communicating with Backend",
                                         f"SALERScope Error {err}")
                    return
            except Exception as e:
                timestamped_print(f"<stop_listmode>: error communicating with backend: {e}")
                messagebox.showerror("Issue Communicating with Backend",
                                     f"<stop_listmode>: Error communicating with backend: {e}")
                return
            self._listmode_running = False

            # set the notifier
            self.run_active_label.deselect()
            self.run_active_label.configure(text="Listmode On")
        else:
            messagebox.showinfo("Notice", "Listmode is already stopped")

    def toggle_pulser(self, *args):
        
        setting = self.pulser.get()
        if self.is_running_message():   # check that the run is off
            if setting:
                self.pulser.deselect()
            else:
                self.pulser.select()
            return

        try:
            for module in range(self.num_modules): 
                resp = self.pipes.set_parameter_value_task(detChan=module*32, name="PULSERENA", value=setting)

                time.sleep(0.1)

                reset_flag, err = ValidateResponse(resp, "<toggle_pulser>")
                if reset_flag:
                    messagebox.showerror("Issue Communicating with Backend",
                                        f"SALERScope Error {err}")
                    return
        except Exception as e:
            timestamped_print(f"<toggle_pulser>: error communicating with backend: {e}")
            messagebox.showerror("Issue Communicating with Backend",
                                 f"<toggle_pulser>: Error communicating with backend: {e}")
            return

    def watch_process(self):
        """
        Watches for the SALERScope.exe process to crash, starts recovery thread if it fails
        """
        while True:

            while not self.reset_watcher.is_set():
                time.sleep(0.1)

            self.reset_watcher.clear() # reset this for next cycle

            pid = self.ss_pid

            try:
                process = psutil.Process(pid)
            except psutil.NoSuchProcess:
                timestamped_print(f"No process found with PID: {pid}")
                return

            while process.is_running():
                if process.status() == psutil.STATUS_ZOMBIE:
                    timestamped_print(f"Process with PID {pid} has become a zombie.")
                    break
                time.sleep(1)

            timestamped_print(f"WATCHER SALERScope.exe process with PID {pid} has terminated unexpectedly.")

            # Handle process termination, restart, etc.
            self.start_recovery.set()

    def recovery_thread(self):
        """
        tries to recover SALERScope, recovery only gets one shot so if it fails, it fails... It uses
        the last known user inputs for everything
        """
        while True:
            while not self.start_recovery.is_set():
                time.sleep(0.1)

            print("Starting Recovery")

            # relaunch the Salerscope Process
            reco_proc, reco_pid1, reco_pid2, reco_path = launch_SALERscope(self.ss_path)

            self.ss_pid = reco_pid1
            self.cmd_pid = reco_pid2

            # reconnect the pipes
            self.pipes.connected = False
            self.pipes.try_reconnect()

            # reinitialize
            # try to initialize with the config file
            resp = self.pipes.init_handel_task_command(self.conf_file)

            # start the hardware
            resp = self.pipes.start_system_task_command()       # no process wrapper so the chance of blocking is lower
            flag, err = ValidateResponse(resp, caller="RECOVERY")

            if flag:
                messagebox.showerror("Critical Error", "Failed to start the hardware in Recovery Mode" + err[0])
                exit(1)

            do_listmode_setup(self.pipes, num_detectors=self.num_modules, use_save_point=True,
                              save_settings=[int(self._trace_length),
                                             int(self._sampling_interval),
                                             int(self._adc_offset),
                                             int(self._trigger_position),
                                             int(self.pulser.get())]) # just for abundance of caution

            time.sleep(0.1)

            # restart listmode if it is running
            if self._listmode_running:
                self.pipes.listmode_start_task_command(mode=1,
                                                       num_modules=self.num_modules,
                                                       folder_path=self._output_folder)

            self.reset_watcher.set()     # restart the watcher thread
            self.start_recovery.clear()  # reset the recovery thread in wait mode

    def read_stdout(self, stream, text_widget):
        """ Thread function that reads stdout and passes the text to a text_widget object"""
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

    def is_running_message(self):
        if self._listmode_running:
            messagebox.showerror(title="Listmode is running!", message="Stop the run to make changes")

        return self._listmode_running


def open_config():
    while True:
        message = "None"
        filename = filedialog.askopenfilename(title="Load Configuration File",
                                              filetypes=(("ini files", "*.ini"), ("All files", "*.*")))
        if filename == '':
            timestamped_print("<open_config>: No file was selected")
            messagebox.showerror("Exiting", "No configuration file chosen, exiting...")
            exit(1)  # the user cancelled the operation
        else:
            validation, message = validate_file(filename, extension=".ini")

            if validation:
                return filename  # the file is good so we will kill the loop

        # file is bad so, we ask the user to try again
        messagebox.showerror("Error Opening Config File", message)


def do_listmode_setup(pipes, num_detectors=1, use_save_point=False, save_settings=None):

    tracelen = default_settings[0]
    sampling_interval = default_settings[1]
    adc_offset = default_settings[2]
    trigger_position = default_settings[3]
    pulser = default_settings[4]

    if use_save_point:
        tracelen = save_settings[0]
        sampling_interval = save_settings[1]
        adc_offset = save_settings[2]
        trigger_position = save_settings[3]
        pulser = save_settings[4]


    time.sleep(0.3)     # run buffer

    # set these acquisition values before starting the run
    for i in range(num_detectors):
        pipes.set_parameter_value_task(i*32, "TRACELEN", tracelen)
        pipes.set_parameter_value_task(i*32, "PULSERENA", pulser)    # set pulser
        pipes.set_parameter_value_task(i*32, "AMRELAY", 1)      # open the relay (always)
        time.sleep(0.5)
        pipes.adjust_offset_task_command(i*32, adc_offset)

    
    pipes.set_acquisition_value_task_command(detChan=-1, name="trace_trigger_position", value=trigger_position)
    pipes.set_acquisition_value_task_command(detChan=-1, name="mapping_mode", value=3.0)
    pipes.set_acquisition_value_task_command(detChan=-1, name="list_mode_variant", value=11)
    pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels", value=0)
    pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels_per_buffer", value=-1)


    for i in range(num_detectors):
        if use_save_point:
            # this needs to run in recovery mode to flash the sampling interval
            pipes.trace_task_command(detChan=i*32, sampling_interval=sampling_interval)
    
    time.sleep(0.3)

def main():

    # setup output time
    init_timestamp(1, 0)

    # if start SALERscope.exe process
    proc, pid1, pid2, good_path = launch_SALERscope(SALERScope_path)
    if proc is None:
        messagebox.showerror("Critical Failure", "SALERScope.exe Failed to start")

    time.sleep(0.5)

    # start up the python Pipe Manager
    pipes = PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    # Please select a prospect generated configuration file
    messagebox.showinfo("Welcome", "Please Select a ProSpect Generated Configuration File")

    # infinite load config loop until the process is cancelled or config is good
    while True:
        config = open_config()  # open firmware

        # Get firmware path, check checksum, replace firmware definition in file if it is not good

        firm_path = get_firmware_path(config)
        if not compare_checksum(firm_path):
            messagebox.showinfo("Notice", "Firmware is incorrect, The software will fix the issue automatically")
            modify_firmware_path(config, known_firmware_paths[0]) # todo right now this only replaces the first firmware

        # try to initialize with the config file
        resp = pipes.init_handel_task_command(config)
        flag, err = ValidateResponse(resp, "[MAIN]StephanLauncher")

        # if good try to start the system, if bad loop back
        if not flag:
            break
        else:
            messagebox.showerror("Config Error", "SALERScope.exe did not like the configuration file: \n" + err + "\n "
                                                                                                                  "Please load a different configuration file")

    # check for the number of modules. this looks at the number_of_channels entry in the ini file
    
    modules = get_num_modules(config_path=config)

    if modules < 1 or modules > 4:
        messagebox.showerror(title="Configuration Error", message=f"Number of Modules detected ({modules}) not in range 1-4. (If this is intentional you must modify this script)")
        exit(1)
    
    if not messagebox.askyesno(title="Notice", message=f"The number of modules in the configuration file is {modules}. Is this correct?"):
        messagebox.showerror(title="Configuration Error", message=f"Please correct your configuration file to include the correct number of modules")
        exit(1)

    # Prepare a screen for setting the trace length, offset, and sampling interval
    app = StephanLauncher(pipes, conf_file=config, ss_path=good_path, ss_pid=pid1, cmd_pid=pid2, num_modules=modules)

    # start the hardware
    wrapper = ProcessWrapper(app, pipes.start_system_task_command, loading_message="Starting the hardware")
    resp = wrapper.run_command()
    flag, err = ValidateResponse(resp, caller="Main")
    if flag:
        messagebox.showerror("Critical Error", "Failed to start the hardware" + err[0])
        exit(1)

    do_listmode_setup(pipes, num_detectors=modules)    # do the initialization routine


    ## debug
    for i in range(modules):
        print(pipes.get_acquisition_value_task_command(i*32, "AMRELAY"))


    app.mainloop()

if __name__ == "__main__":
    main()
