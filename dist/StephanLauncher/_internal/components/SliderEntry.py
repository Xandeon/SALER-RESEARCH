# Benjamin Waters | CSM SALER Research | 5/20/2024

import tkinter as tk
import customtkinter as ctk
import math
import numpy as np

ctk.set_appearance_mode("dark")
#ctk.set_default_color_theme('themes/vampire.json')

class SliderEntryWidget(ctk.CTkFrame):
    def __init__(self, parent,
                 label_text=None,
                 label_anchor='w',  # north, east, west, center (n, e, w, c)
                 slider_width=150,
                 slider_default=50,
                 slider_from=0,
                 slider_to=100,
                 slider_step_size=None,
                 entry_width=45,
                 command=None,              # visual command
                 release_command=None,      # important command
                 ):
        super().__init__(parent)
        self.parent = parent

        self.label_text = label_text
        self.label_anchor = label_anchor
        self.slider_default = slider_default
        self.slider_width = slider_width
        self.slider_from = slider_from
        self.slider_to = slider_to
        self.slider_step_size = 0.01 if slider_step_size is None else slider_step_size
        self.entry_width = entry_width
        self.command = command
        self.release_command = release_command

        self.entry_text = tk.StringVar()
        self.entry_text.set(f'{self.slider_default}')
        self.widgets = []

        self.value = self.slider_from

        # Slider setup
        self.num_steps = int(np.abs(self.slider_to-self.slider_from)/self.slider_step_size)
        self.slider = ctk.CTkSlider(self,
                                    width=self.slider_width,
                                    from_=self.slider_from,
                                    to=self.slider_to,
                                    number_of_steps=self.num_steps,
                                    command=self.update_slider)
        self.slider.set(self.slider_default)
        self.slider.bind('<ButtonRelease-1>', self.do_release_command)
        self.widgets.append(self.slider)

        # entry setup
        self.entry = ctk.CTkEntry(self, textvariable=self.entry_text, width=self.entry_width)
        self.entry.bind(['<Return>'], command=self.on_return)
        self.entry.bind(['<FocusOut>'], command=self.on_focus_out)

        self.widgets.append(self.entry)

        # label setup
        if self.label_text is not None:
            self.label = ctk.CTkLabel(self, text=self.label_text)

            if self.label_anchor == 'w':
                self.pack_order = [2, 0, 1]
            elif self.label_anchor == 'e':
                self.pack_order = [0, 1, 2]
            elif self.label_anchor == 'c':
                self.pack_order = [0, 2, 1]
            else:
                self.pack_order = [2, 0, 1]

            self.widgets.append(self.label)
        else:
            self.pack_order = [0, 1]

        for i in self.pack_order:
            self.widgets[i].pack(side='left', padx=2, pady=2)

    def update_slider(self, value):
        self.focus()    # if the entry is selected this removes the cursor
        self.value = value
        self.entry_text.set(f'{value:.2f}')
        self.do_command()

    def override_slider(self):
        self.slider.set(self.value)

    def on_return(self, *args):
        self.update_entry()
        self.do_release_command()
        self.focus()

    def on_focus_out(self, *args):
        self.update_entry()

    def update_entry(self, override=None):
        if override is not None:
            temp_value = self.validate_entry(self.value, override)
        else:
            temp_value = self.validate_entry(self.value, self.entry_text.get())
        self.value = temp_value
        self.entry_text.set(self.value)
        self.override_slider()
        self.do_command()

    def validate_entry(self, before, string_number):

        temp_value = before     # a known good value

        try:
            temp_value = float(string_number)
        except ValueError:
            print("The string cannot be converted to a float.")

        if temp_value > self.slider_to:
            temp_value = self.slider_to
        if temp_value < self.slider_from:
            temp_value = self.slider_from
        if temp_value % self.slider_step_size != 0:
            temp_value = math.ceil(temp_value / self.slider_step_size) * self.slider_step_size

        return temp_value

    def do_command(self):
        if self.command is not None:
            self.command(self.value)    # return the internal value to the command

    def do_release_command(self, *args):
        if self.release_command is not None:
            self.release_command(self.value)

    # these are nice but not necessary
    def configure_slider(self, **kwargs):
        self.slider.configure(**kwargs)

    def configure_entry(self, **kwargs):
        self.entry.configure(**kwargs)

    def configure_label(self, **kwargs):
        self.label.configure(**kwargs)

    def get(self):
        return self.value

    def set(self, new_value):
        self.update_entry(override=new_value)



def test_command(*args):
    print(f"{args[0]}")


if __name__ == '__main__':

    root = tk.Tk()
    root.geometry("250x35")
    root.title('Slider Entry Widget')

    slider_entry = SliderEntryWidget(root, label_text='Slider',
                                     label_anchor='w', slider_to=128, slider_step_size=16, command=test_command)
    slider_entry.pack()

    slider_entry.set('3.3')
    print(f'{slider_entry.get()}')

    root.mainloop()



