

import os
import sys
import time
from tkinter import messagebox, filedialog
import subprocess
import atexit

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
            command = f"start cmd /k {exe_path}"
            try:

                process = subprocess.Popen(["cmd", "/c", command],
                                           creationflags=subprocess.CREATE_NEW_CONSOLE,
                                           stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE)

                atexit.register(process.terminate)  # make sure the process closes when anything main does Todo unregister this while listmode is going
                print(f"Started process with PID: {process.pid}")
                return process  # exit the loop if it is all good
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


def watch_process(process)



if __name__ == "__main__":
    SALERScope_path = ".\\..\\Handel-Releases-1.2.17-BUILD-HERE\\scons-out\\rel-x86\\staging\\SALERScope.exe"

    proc = launch_SALERscope(SALERScope_path)

    print("hmmm")

    while True:

        retcode = proc.poll()
        if retcode is not None:
            print(f"process is running {retcode}")
            time.sleep(0.5)






