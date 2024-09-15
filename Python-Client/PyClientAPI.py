
# Benjamin Waters | CSM SALER Research | 9/14/2024

# The hope for this file is that it is more friendly to use than PipeManager.
# Better names, better wrapping, better initialization which will hopefully 
# make it less painful to use.

import os
import subprocess
import psutil
import atexit
import signal
from tkinter import filedialog, messagebox
import hashlib

# Custom
from utils.TimestampPrint import timestamped_print, init_timestamp
from PipeManager2 import PipeManager
import PipeManager2 as pm

init_timestamp(1, 0)

# These are the named pipes that SALERScope.exe creates. These are defined also in 'frontend_pipe_manager.h'
# these should never be changed unless you also want to rebuild SALERScope.exe
READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

# This path is just a default, the program will try and if this fails it will ask the user to go find the executable
SALERScope_exe = "SALERScope.exe"
script_dir = os.path.dirname(os.path.abspath(__file__)) # get the current directory for the top script, yes this script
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

# **************************************************************************************************
# ********************************* SALERScope.exe Helper functions ********************************
# **************************************************************************************************

def launch_SALERscope(path):
    """
    Launches SALERScope.exe (C Backend) in a subprocess and redirects the output to pipes can be used in python process
    It ensure that the executable is at least called SALERScope.exe as using the checksum would be difficult as it
    constantly changes with any rebuild, such would require the build system to update this file

    It is notable that redirecting the output just causes crashes so it is mostly disabled 

    Returns:
        process (Popen[str]): the process running SALERScope, None if the launch failed
    """
    exe_path = path
    process = None
    while True:

        err = None

        if os.path.basename(exe_path) != "SALERScope.exe":                      # check name == SALERScope.exe
            err = f"{os.path.basename(exe_path)} is not SALERScope.exe"

        if not (os.path.isfile(exe_path) and os.access(exe_path, os.X_OK)):     # check it is accessable and executable
            err = f"{exe_path} does not exist or is not executable"

        if err is None:
            # try to launch the process
            command = f"start cmd /k {os.path.abspath(exe_path)}"   # launches in CMD so the script doesnt get blocked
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
                    # iterate over processes until it finds SALERscope, (I wrote this 20 days ago in a deep trance. No idea how it works)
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

                atexit.register(lambda: kill_process(ss_pid))   # make sure the process closes when main does
                atexit.register(lambda: kill_process(cmd_pid))  # make sure the process closes when main does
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

def kill_process(pid):
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"Process with PID {pid} has been terminated.")
    except OSError as e:
        print(f"Error: {e}")

# **************************************************************************************************
# ********************************* Configuration File Helper Funcs ********************************
# **************************************************************************************************

def validate_file(filepath, extension=None) -> tuple[bool, str]:
    """
    Validates if a file is exists, readable, and writable

    Args:
        filepath (str): filepath to be validated
        extension (str): the desired extension, ex: ".png", ".jpg", ".ini"

    Returns:
        tuple[bool, str]
        bool: True if the file is exists, readable, and writable, False, otherwise
        str: Good message or Error message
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

def open_config():
    while True:
        message = "None"
        filename = filedialog.askopenfilename(title="Load Configuration File",
                                              filetypes=(("ini files", "*.ini"), ("All files", "*.*")))
        if filename == '':
            print("<open_config>: No file was selected")
            messagebox.showerror("Exiting", "No configuration file chosen, exiting...")
            exit(1)  # the user cancelled the operation
        else:
            validation, message = validate_file(filename, extension=".ini")

            if validation:
                return filename  # the file is good so we will kill the loop

        # file is bad so, we ask the user to try again
        messagebox.showerror("Error Opening Config File", message)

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

def check_and_fix_firmware(config):
    """Checks the firmware in the configuration file against a known checksum and replaces it with a listmode 11 version"""
    firm_path = get_firmware_path(config)
    if not compare_checksum(firm_path):
        messagebox.showinfo("Notice", "Firmware is incorrect, The software will fix the issue automatically")
        modify_firmware_path(config, known_firmware_paths[0]) # right now this only replaces the first decimation

# **************************************************************************************************
# ********************************* System Manager Class *******************************************
# **************************************************************************************************

class SystemManager():
    def __init__(self):
        self.pipes = PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    def init_handel(self, file_path: str, ask_ini=False) -> pm.InitHandelTaskResponse:
        """
        User-friendly wrapper for init_handel_task_command.
        """
        return self.pipes.init_handel_task_command(file_path, ask_ini)

    def start_system(self) -> pm.StartSystemTaskResponse:
        """
        User-friendly wrapper for start_system_task_command.
        """
        return self.pipes.start_system_task_command()

    def get_acquisition_value(self, detChan: int, name: str) -> pm.GetAcquisitionValueTaskResponse:
        """
        User-friendly wrapper for get_acquisition_value_task_command.
        """
        return self.pipes.get_acquisition_value_task_command(detChan, name)

    def set_acquisition_value(self, detChan: int, name: str, value: float) -> pm.SetAcquisitionValueTaskResponse:
        """
        User-friendly wrapper for set_acquisition_value_task_command.
        """
        return self.pipes.set_acquisition_value_task_command(detChan, name, value)

    def get_parameter_value(self, detChan: int, name: str) -> pm.GetParameterValueTaskResponse:
        """
        User-friendly wrapper for get_parameter_value_task.
        """
        return self.pipes.get_parameter_value_task(detChan, name)

    def set_parameter_value(self, detChan: int, name: str, value) -> pm.SetParameterValueTaskResponse:
        """
        User-friendly wrapper for set_parameter_value_task.
        """
        return self.pipes.set_parameter_value_task(detChan, name, value)

    def adjust_offset(self, detChan: int, offset: float) -> pm.AdjustOffsetTaskResponse:
        """
        User-friendly wrapper for adjust_offset_task_command.
        """
        return self.pipes.adjust_offset_task_command(detChan, offset)

    def trace_task(self, detChan: int, sampling_interval: int) -> pm.TraceTaskResponse:
        """
        User-friendly wrapper for trace_task_command.
        """
        return self.pipes.trace_task_command(detChan, sampling_interval)

    def listmode_start(self, mode: int, num_modules: int, folder_path: str) -> pm.ListmodeStartTaskResponse:
        """
        User-friendly wrapper for listmode_start_task_command.
        """
        return self.pipes.listmode_start_task_command(mode, num_modules, folder_path)

    def listmode_stop(self) -> pm.ListmodeStopTaskResponse:
        """
        User-friendly wrapper for listmode_stop_task_command.
        """
        return self.pipes.listmode_stop_task_command()

    def bias_scan(self, detChan: int) -> pm.BiasScanTaskResponse:
        """
        User-friendly wrapper for bias_scan_task_command.
        """
        return self.pipes.bias_scan_task_command(detChan)

    def save_system(self, file_path: str) -> pm.SaveSystemTaskResponse:
        """
        User-friendly wrapper for save_system_task_command.
        """
        return self.pipes.save_system_task_command(file_path)    



