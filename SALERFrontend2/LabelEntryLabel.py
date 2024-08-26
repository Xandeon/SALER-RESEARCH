# Benjamin Waters | CSM SALER Research


import tkinter as tk
import customtkinter as ctk
import math

class LabelEntryLabelWidget(ctk.CTkFrame):
    def __init__(self, parent,
                 front: str,
                 back: str,
                 def_value: float,
                 min_value: float,
                 max_value: float,
                 step_size=None,
                 global_padding=1,
                 entry_width=45,
                 state='normal',
                 command=None):
        super().__init__(parent)
        self.parent = parent

        self.numeric_var = def_value
        self.numeric_var_text = tk.StringVar()
        self.numeric_var_text.set(f'{self.numeric_var}')

        self.min_value = min_value
        self.max_value = max_value
        self.step_size = step_size
        self.entry_width = entry_width
        self.command = command

        self.global_padding = global_padding

        self.front_label = ctk.CTkLabel(self, text=front)
        self.front_label.grid(row=0, column=0, padx=self.global_padding, pady=self.global_padding, sticky='w')

        self.entry = ctk.CTkEntry(self, width=self.entry_width, textvariable=self.numeric_var_text, state=state)
        self.entry.grid(row=0, column=1, padx=self.global_padding, pady=self.global_padding, sticky='w')
        self.entry.bind("<Return>", command=self.on_return)
        # self.entry.bind("<FocusOut>", command=self.on_focus_out)

        self.back_label = ctk.CTkLabel(self, text=back)
        self.back_label.grid(row=0, column=2, padx=self.global_padding, pady=self.global_padding, sticky='w')

    def get_numeric_var(self):
        return self.numeric_var

    def on_focus_out(self, *args):
        self.validate_input()
        self.run_command(*args)

    def on_return(self, *args):
        self.validate_input()
        self.focus()
        self.run_command(*args)

    def run_command(self, *args):
        if self.command is not None:
            self.command(*args)

    def set_numeric_var(self, override):
        self.numeric_var = override
        self.numeric_var_text.set(f"{self.numeric_var}")

    def set_state(self, setting: str):
        self.entry.configure(state=setting)

    def validate_input(self):

        temp_value = self.numeric_var   # set to last value automatically if checks fail

        try:
            temp_value = float(self.numeric_var_text.get())
        except Exception as e:
            print(f"{e}")

        if temp_value > self.max_value:
            temp_value = self.max_value
        if temp_value < self.min_value:
            temp_value = self.min_value
        if self.step_size is not None:
            if temp_value % self.step_size != 0:
                temp_value = math.ceil(temp_value / self.step_size) * self.step_size

        self.numeric_var = temp_value
        # print(f"<label_entry_label> >Updated text variable to {self.numeric_var}")
        self.numeric_var_text.set(f'{self.numeric_var}')



