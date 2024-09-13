

# Benjamin Waters | CSM SALER Research | 8/24/2024

import queue
import time

import customtkinter as ctk
import threading

class ProcessWrapper:
    """
    Wraps up a command and shows a loading box. This process is blocking and will block the main thread.
    Should be used for backend commands that have a long wait time such as start_system or bias scans

    This is specifically for use in tk environment where threading gets complicated. Single stream output like
    terminal is not necessary.
    """
    def __init__(self, tk_master, process, *args, loading_message=None, show_window=True, **kwargs):
        self.tk_master = tk_master
        self.process = process
        self.loading_message = "Loading..." if loading_message is None else loading_message
        self.show_window = show_window
        self.args = args
        self.kwargs = kwargs
        self.loading_box = None
        self.return_queue = queue.Queue()

        self.command = self.wrap_long_process()
        self.result = None
        self.result_ready = ctk.BooleanVar(value=False)

    def run_command(self):
        """ Runs the wrapped command and returns the output"""
        self.command()
        self.tk_master.wait_variable(self.result_ready)
        return self.result

    def wrap_long_process(self):
        """
        defines a command that opens schedules the opening of the loading box, the original command,
        and runs a loop checking for the result

        Returns:
            wrapped command
        """
        def command():
            if self.show_window:
                self.tk_master.after(0, self.show_loading_box)
            self.tk_master.after(0, self.start_process_thread)
            self.tk_master.after(100, self.check_for_result)
        return command

    def show_loading_box(self):
        """
        Shows a loading box and locks out the main window
        """
        self.loading_box = ctk.CTkToplevel(self.tk_master)
        self.loading_box.title("Loading")
        self.loading_box.geometry("200x100")
        self.loading_box.grab_set()

        self.loading_label = ctk.CTkLabel(self.loading_box, text=self.loading_message)
        self.loading_label.pack(expand=True, pady=20)

        self.loading_box.transient(self.tk_master)
        self.loading_box.wait_window(self.loading_box)

    def check_for_result(self):
        """
        Periodically checks if the process has completed and retrieves the result.
        """
        try:
            self.result = self.return_queue.get_nowait()  # Try to get the result without blocking
            self.on_process_complete()
        except queue.Empty:
            # If the result is not yet available, check again after 100ms
            self.tk_master.after(100, self.check_for_result)

    def start_process_thread(self):
        threading.Thread(target=self.run_long_process, daemon=True).start()

    def run_long_process(self):
        """
        Runs the desired process anc closes the loading box
        """
        ret = self.process(*self.args, **self.kwargs)
        self.return_queue.put_nowait(ret)   # place return value into a queue

    def on_process_complete(self):
        if self.loading_box:
            self.tk_master.after(0, self.loading_box.destroy())
        self.result_ready.set(True)


def test_command(dur, a, b):
    for i in range(dur):
        time.sleep(1)
        print(f"Hello + {i + 1}")
    return a + b

def button_command(tk_root, *args):
    wrapper = ProcessWrapper(tk_root, lambda: test_command(5, 8, 14))
    result = wrapper.run_command()

    print(result)

if __name__ == '__main__':
    root = ctk.CTk()
    root.geometry("500x500")

    button = ctk.CTkButton(root, text="press me", command=lambda: button_command(root))
    button.pack(expand=True, fill='both')

    root.mainloop()



























