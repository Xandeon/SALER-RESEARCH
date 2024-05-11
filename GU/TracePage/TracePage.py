
import tkinter as tk
import customtkinter as ctk
import numpy as np
import math
from GraphWidgets import DynamicGraphWidget, StraightLine

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class TracePage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        # vars -------------------------------------

        self._sampling_interval = 20    # nanoseconds
        self._sampling_interval_text = tk.StringVar()
        self._sampling_interval_text.set(f'{self._sampling_interval}')

        self._trace_length = 4096

        self._offset = 512
        self._offset_text = tk.StringVar()
        self._offset_text.set(f'{self._offset}')

        self._trigger_position = 512
        self._trigger_position_text = tk.StringVar()
        self._trigger_position_text.set(f'{self._trigger_position}')

        # Main Frame configuration  -----------------

        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.grid_columnconfigure(0, weight=2, minsize=220)
        self.grid_columnconfigure(1, weight=1, minsize=100)

        # ------------------------------------------------ Channel picker (0,0) ----------------------------------------

        self.channel_picker = ctk.CTkFrame(self, fg_color='green', border_color='white', border_width=1, width=250,
                                      height=150, corner_radius=0)
        self.channel_picker.grid(row=0, column=0, padx=10, pady=10)
        self.cp_label = ctk.CTkLabel(self.channel_picker, width=200, height=150, text="Channel Picker",
                                font=ctk.CTkFont(size=20, weight="bold"))
        self.cp_label.grid(row=0, column=0)

        # ------------------------------------------------ Tool Bar (1,0) ----------------------------------------------

        # tcb
        self.trace_side_bar = ctk.CTkScrollableFrame(self, fg_color='blue', border_color='white', border_width=1,
                                                corner_radius=0, width=220)
        self.trace_side_bar.grid(row=1, column=0, rowspan=1, sticky='nsew')

        # ---------------------------------------- Trace Settings

        self.trace_settings_label = ctk.CTkLabel(self.trace_side_bar, text='Trace Settings', font=ctk.CTkFont(size=12))
        self.trace_settings_label.grid(row=0, column=0, padx=10, sticky='w')

        # sampling interval setting
        self.tcb_frame1 = ctk.CTkFrame(self.trace_side_bar, fg_color='purple')
        self.tcb_frame1.grid(row=1, column=0, sticky='nsew')

        self.sampling_interval_label = ctk.CTkLabel(self.tcb_frame1, text='Sampling Interval:', font=ctk.CTkFont(size=12))
        self.sampling_interval_label.grid(row=0, column=0, padx=1)

        self.sampling_interval_input = ctk.CTkEntry(self.tcb_frame1, width=75, textvariable=self._sampling_interval_text)
        self.sampling_interval_input.grid(row=0, column=1, padx=5)
        self.sampling_interval_input.bind("<Return>", command=self.update_sampling_interval)
        self.sampling_interval_input.bind("<FocusOut>", command=self.update_sampling_interval)

        self.sampling_interval_units = ctk.CTkLabel(self.tcb_frame1, text='ns', font=ctk.CTkFont(size=12))
        self.sampling_interval_units.grid(row=0, column=2)

        # trace length setting
        self.tcb_frame2 = ctk.CTkFrame(self.trace_side_bar, fg_color='red')
        self.tcb_frame2.grid(row=2, column=0, sticky='nsew')

        self.trace_length_label = ctk.CTkLabel(self.tcb_frame2, text='Trace Length:', font=ctk.CTkFont(size=12))
        self.trace_length_label.grid(row=0, column=0, padx=1)

        self.trace_length_options = ctk.CTkOptionMenu(self.tcb_frame2, values=['128', '256', '1024', '2048', '4096', '8192'],
                                                      command=self.update_trace_length, width=60, height=25, anchor='w')
        self.trace_length_options.grid(row=0, column=1, padx=5)
        self.trace_length_options.set('4096')

        self.trace_length_units = ctk.CTkLabel(self.tcb_frame2, text='samples', font=ctk.CTkFont(size=12))
        self.trace_length_units.grid(row=0, column=2)

        # offset setting
        self.tcb_frame3 = ctk.CTkFrame(self.trace_side_bar, fg_color='purple')
        self.tcb_frame3.grid(row=3, column=0, sticky='nsew')

        self.offset_label = ctk.CTkLabel(self.tcb_frame3, text='Offset:', font=ctk.CTkFont(size=12))
        self.offset_label.grid(row=0, column=0, padx=1)

        self.offset_input = ctk.CTkEntry(self.tcb_frame3, width=75, textvariable=self._offset_text)
        self.offset_input.grid(row=0, column=1, padx=5)
        self.offset_input.bind("<Return>", command=self.update_offset)
        self.offset_input.bind("<FocusOut>", command=self.update_offset)

        self.offset_units = ctk.CTkLabel(self.tcb_frame3, text='units', font=ctk.CTkFont(size=12))
        self.offset_units.grid(row=0, column=2)

        # --------------------------------------------------- Trigger Settings

        self.trigger_settings_label = ctk.CTkLabel(self.trace_side_bar, text='Trigger Settings', font=ctk.CTkFont(size=12))
        self.trigger_settings_label.grid(row=4, column=0, padx=10, sticky='w')

        # enable button
        self.trigger_enable_switch = ctk.CTkSwitch(self.trace_side_bar, text='Enable Trigger')
        self.trigger_enable_switch.grid(row=5, column=0, padx=10, sticky='w')

        # trigger position slider
        self.trigger_position_label = ctk.CTkLabel(self.trace_side_bar, text='Trigger Position:', font=ctk.CTkFont(size=12))
        self.trigger_position_label.grid(row=6, column=0, padx=10, sticky='w')

        self.tcb_frame4 = ctk.CTkFrame(self.trace_side_bar, fg_color='cyan')
        self.tcb_frame4.grid(row=7, column=0, sticky='nsew')

        self.trigger_position_slider = ctk.CTkSlider(self.tcb_frame4, width=150, from_=0, to=self._trace_length, number_of_steps=int(self._trace_length / 16),
                                                     command=self.update_trigger_position)
        self.trigger_position_slider.grid(row=0, column=0, padx=5, sticky='w')
        self.trigger_position_slider.set(self._trigger_position)

        self.trigger_position_entry = ctk.CTkEntry(self.tcb_frame4, width=45, textvariable=self._trigger_position_text)
        self.trigger_position_entry.grid(row=0, column=1, padx=6, sticky='w')
        self.trigger_position_entry.bind("<Return>", command=self.update_trigger_position2)

        # ------------------------------------------------- Filter Settings --------------------------------------------


        # ------------------------------------------------- Trace Action Buttons ---------------------------------------


        # ------------------------------------------------- Dynamic Graph ----------------------------------------------

        self.graph = DynamicGraphWidget(self, figsize=(10, 4), x_label='Samples', y_label='ADC Counts', title='Scope')
        self.graph.grid(row=1, column=1, padx=2, pady=2)
        self.graph.set_x_range((0, self._trace_length))

        self.trigger_position_line = StraightLine(point=self._trigger_position, color='red', linewidth=2, alpha=0.3)
        self.graph.add_straight_line(self.trigger_position_line)

        # ------------------------------------------------- Viewport Options -------------------------------------------


    def update_sampling_interval(self, *args):

        temp_value = self._sampling_interval

        try:
            temp_value = int(self._sampling_interval_text.get())
        except Exception as e:
            print(f"{e}")

        if temp_value < 20:
            temp_value = 20
        if temp_value > 10000:
            temp_value = 10000
        if temp_value % 20 != 0:
            temp_value = math.ceil(temp_value/20)*20

        self._sampling_interval = int(temp_value)
        print(f'Sampling Interval Changed to: {self._sampling_interval} nanoseconds')

        self._sampling_interval_text.set(f'{self._sampling_interval}')
        self.focus()

    def update_trace_length(self, value: str):

        print(f'Set trace length to value: {value}')
        self._trace_length = int(value)

        # update slider attributes
        self.trigger_position_slider.configure(to=self._trace_length, number_of_steps=int(self._trace_length / 16))
        self.trigger_position_slider.set(self._trigger_position)

    def update_offset(self, *args):
        temp_value = self._offset

        try:
            temp_value = int(self._offset_text.get())
        except Exception as e:
            print(f"{e}")

        if temp_value < 128:
            temp_value = 128
        if temp_value > 8192:
            temp_value = 8192
        if temp_value % 128 != 0:
            temp_value = math.ceil(temp_value/128)*128

        self._offset = int(temp_value)
        print(f'Offset changed to: {self._offset}')

        self._offset_text.set(f'{self._offset}')
        self.focus()

    def update_trigger_position(self, value):
        # slider method
        self._trigger_position = int(value)
        print(f'Trigger Position Changed to: {self._trigger_position}')

        # update entry_box
        self._trigger_position_text.set(f'{self._trigger_position}')

        # update line
        self.trigger_position_line.set_point(self._trigger_position)
        self.graph.extern_update()

    def update_trigger_position2(self, *args):
        # entry box method
        temp_value = self._trigger_position
        try:
            temp_value = int(self._trigger_position_text.get())
        except Exception as e:
            print(f"{e}")

        # validate input
        if temp_value > self._trace_length:
            temp_value = self._trace_length
        if temp_value < 0:
            temp_value = 0
        if temp_value % 16 != 0:
            temp_value = math.ceil(temp_value / 16) * 16

        self._trigger_position = int(temp_value)
        print(f'Trigger Position Changed to: {self._trigger_position}')

        # update_slider
        self.trigger_position_slider.set(self._trigger_position)

        # update entry_box
        self._trigger_position_text.set(f'{self._trigger_position}')

        # focus away form entry box
        self.focus()


if __name__ == "__main__":
    app_width_default = 1400
    app_height_default = 800

    root = ctk.CTk()

    root.title("Trace Page Test")
    root.geometry(f'{app_width_default}x{app_height_default}')

    page = TracePage(root)  # <-Frame holds everything
    page.pack(side='top', fill='y', expand=True)    # place in main app differently

    root.mainloop()







