

import os
import sys
import time
from tkinter import messagebox, filedialog
import subprocess
import atexit
import signal
import threading

import psutil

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

                process.wait(timeout=10)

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
                return process, ss_pid, cmd_pid  # exit the loop if it is all good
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


start_recovery = threading.Event()

def watch_process(pid, *args):

    try:
        process = psutil.Process(pid)
    except psutil.NoSuchProcess:
        print(f"No process found with PID: {pid}")
        return

    while process.is_running():
        if process.status() == psutil.STATUS_ZOMBIE:
            print(f"Process with PID {pid} has become a zombie.")
            break
        time.sleep(1)

    print(f"WATCHER: Process with PID {pid} has terminated.")
    # Handle process termination, restart, etc.

    start_recovery.set()

def recovery_thread():

    while not start_recovery.is_set():
        time.sleep(0.1)

    print("Starting Recovery")
    start_recovery.clear()

    pass


if __name__ == "__main__":
    SALERScope_path = ".\\..\\Handel-Releases-1.2.17-BUILD-HERE\\scons-out\\rel-x86\\staging\\SALERScope.exe"

    process, pid1, pid2 = launch_SALERscope(SALERScope_path)

    threading.Thread(target=watch_process, args=(pid1, None), daemon=True).start()
    threading.Thread(target=recovery_thread, daemon=True).start()

    while True:
        time.sleep(1)







