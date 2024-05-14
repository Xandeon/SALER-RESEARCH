
import tkinter as tk
import customtkinter as ctk
import numpy as np
import math
from GraphWidgets import DynamicGraphWidget, StaticGraphWidget
from LabelEntryLabel import LabelEntryLabelWidget

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class TracePage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        # vars -------------------------------------

        self._sampling_interval = 20    # nanoseconds
        self._trace_length = 4096
        self._offset = 512

        self._trigger_position = 512
        self._trigger_position_text = tk.StringVar()
        self._trigger_position_text.set(f'{self._trigger_position}')

        # Main Frame configuration  -----------------

        self.grid_rowconfigure(0, weight=1, minsize=100)
        self.grid_rowconfigure(1, weight=1, minsize=400)
        self.grid_rowconfigure(2, weight=1, minsize=150)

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
        self.trace_side_bar.grid(row=1, column=0, rowspan=2, sticky='nsew')

        # ---------------------------------------- Trace Settings

        self.trace_settings_label = ctk.CTkLabel(self.trace_side_bar, text='Trace Settings:', font=ctk.CTkFont(size=12))
        self.trace_settings_label.grid(row=0, column=0, padx=10, sticky='w')

        self.sampling_interval_lel = LabelEntryLabelWidget(self.trace_side_bar, "Sampling Interval", "ns",
                                                           def_value=20.0, min_value=20, max_value=100000, step_size=20,
                                                           fg_color='purple', global_padding=1, entry_width=60,
                                                           command=self.update_sampling_interval)
        self.sampling_interval_lel.grid(row=1, column=0, sticky='nsew')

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
        self.offset_lel = LabelEntryLabelWidget(self.trace_side_bar, "Offset:", 'units',
                                                def_value=512.0,
                                                min_value=128,
                                                max_value=8192-128,
                                                step_size=128, fg_color='purple', entry_width=60,
                                                command=self.update_offset)
        self.offset_lel.grid(row=3, column=0, sticky='nsew')

        # --------------------------------------------------- Trigger Settings

        self.trigger_settings_label = ctk.CTkLabel(self.trace_side_bar, text='Trigger Settings:', font=ctk.CTkFont(size=12))
        self.trigger_settings_label.grid(row=4, column=0, padx=10, sticky='w')

        # enable button
        self.trigger_enable_switch = ctk.CTkSwitch(self.trace_side_bar, text='Enable Trigger')
        self.trigger_enable_switch.grid(row=5, column=0, padx=10, sticky='w')
        self.trigger_enable_switch.select()     # default on

        # trigger position slider
        self.trigger_position_label = ctk.CTkLabel(self.trace_side_bar, text='Trigger Position:', font=ctk.CTkFont(size=12))
        self.trigger_position_label.grid(row=6, column=0, padx=10, sticky='w')

        self.tcb_frame4 = ctk.CTkFrame(self.trace_side_bar, fg_color='cyan')
        self.tcb_frame4.grid(row=7, column=0, sticky='nsew')

        self.trigger_position_slider = ctk.CTkSlider(self.tcb_frame4, width=150, from_=0, to=self._trace_length,
                                                     number_of_steps=int(self._trace_length / 16),
                                                     command=self.update_trigger_position)
        self.trigger_position_slider.grid(row=0, column=0, padx=5, sticky='w')
        self.trigger_position_slider.set(self._trigger_position)

        self.trigger_position_entry = ctk.CTkEntry(self.tcb_frame4, width=45, textvariable=self._trigger_position_text)
        self.trigger_position_entry.grid(row=0, column=1, padx=6, sticky='w')
        self.trigger_position_entry.bind("<Return>", command=self.update_trigger_position2)

        # ------------------------------------------------- Filter Settings --------------------------------------------
        self.filter_settings_label = ctk.CTkLabel(self.trace_side_bar, text="Filter Settings:", font=ctk.CTkFont(size=12))
        self.filter_settings_label.grid(row=8, column=0, padx=10, sticky='w')

        self.tcb_frame5 = ctk.CTkFrame(self.trace_side_bar, fg_color='#B2C248')
        self.tcb_frame5.grid(row=9, column=0, sticky='nsew')

        # fast filter settings
        self.fast_filter_frame = ctk.CTkFrame(self.tcb_frame5, fg_color='#DC143C', border_color='red', border_width=2, width=120)
        self.fast_filter_frame.grid(row=0, column=0, sticky='nsew')

        self.fast_filter_enable = ctk.CTkSwitch(self.fast_filter_frame, text='Fast', onvalue='normal', offvalue='disabled',
                                                command=self.toggle_fast_filter_settings)
        self.fast_filter_enable.grid(row=0, column=0, padx=0.5, sticky='w')

        self.ff_thresh_lel = LabelEntryLabelWidget(self.fast_filter_frame, 'Threshold:', '', def_value=0.0, min_value=0.0,
                                                   max_value=1000.0, fg_color='purple', state=self.fast_filter_enable.get())
        self.ff_thresh_lel.grid(row=1, column=0, sticky='nsew')

        self.ff_rise_lel = LabelEntryLabelWidget(self.fast_filter_frame, 'Fast \u03C4', 'us', def_value=0.0, min_value=0.0,
                                                 max_value=1000.0, fg_color='green', state=self.fast_filter_enable.get())
        self.ff_rise_lel.grid(row=2, column=0, sticky='nsew')

        self.ff_flat_lel = LabelEntryLabelWidget(self.fast_filter_frame, 'Flat \u03C4', 'us', def_value=0.0, min_value=0.0,
                                                 max_value=1000.0, fg_color='purple', state=self.fast_filter_enable.get())
        self.ff_flat_lel.grid(row=3, column=0, sticky='nsew')

        self.ff_fall_lel = LabelEntryLabelWidget(self.fast_filter_frame, 'Fall \u03C4', 'us', def_value=0.0, min_value=0.0,
                                                 max_value=1000.0, fg_color='#6495ED', state=self.fast_filter_enable.get())
        self.ff_fall_lel.grid(row=4, column=0, sticky='nsew')

        self.ff_preview_label = ctk.CTkLabel(self.fast_filter_frame, text='Preview:')
        self.ff_preview_label.grid(row=5, column=0, padx=5, sticky='w')

        # static graph for preview todo update preview from settings
        self.ff_preview_graph = StaticGraphWidget(self.fast_filter_frame)
        self.ff_preview_graph.grid(row=6, column=0, padx=1, pady=1, sticky='nsew')


        # slow filter settings
        self.slow_filter_frame = ctk.CTkFrame(self.tcb_frame5, fg_color='#00008B', border_color='green', border_width=2, width=120)
        self.slow_filter_frame.grid(row=0, column=1, sticky='nsew')

        self.slow_filter_enable = ctk.CTkSwitch(self.slow_filter_frame, text='Slow', onvalue='normal', offvalue='disabled',
                                                command=self.toggle_slow_filter_settings)
        self.slow_filter_enable.grid(row=0, column=0, padx=0.5, sticky='w')

        self.sf_thresh_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Threshold:', '', def_value=0.0, min_value=0.0,
                                                   max_value=1000.0, fg_color='orange', state=self.slow_filter_enable.get())
        self.sf_thresh_lel.grid(row=1, column=0, sticky='nsew')

        self.sf_rise_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Slow \u03C4', 'us', def_value=0.0, min_value=0.0,
                                                 max_value=1000.0, fg_color='brown', state=self.slow_filter_enable.get())
        self.sf_rise_lel.grid(row=2, column=0, sticky='nsew')

        self.sf_flat_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Flat \u03C4', 'us', def_value=0.0, min_value=0.0,
                                                 max_value=1000.0, fg_color='pink', state=self.slow_filter_enable.get())
        self.sf_flat_lel.grid(row=3, column=0, sticky='nsew')

        self.sf_fall_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Fall \u03C4', 'us', def_value=0.0, min_value=0.0,
                                                 max_value=1000.0, fg_color='#FF4500', state=self.slow_filter_enable.get())
        self.sf_fall_lel.grid(row=4, column=0, sticky='nsew')

        self.sf_preview_label = ctk.CTkLabel(self.slow_filter_frame, text='Preview:')
        self.sf_preview_label.grid(row=5, column=0, padx=5, sticky='w')

        # static graph for preview todo update preview from settings
        self.sf_preview_graph = StaticGraphWidget(self.slow_filter_frame)
        self.sf_preview_graph.grid(row=6, column=0, padx=1, pady=1, sticky='nsew')

        # ------------------------------------------------- Trace Action Buttons ---------------------------------------

        self.trace_actions_frame = ctk.CTkFrame(self, fg_color='#4B0082')
        self.trace_actions_frame.grid(row=0, column=1, padx=2, pady=2, sticky='sw')

        self.capture_trace_button = ctk.CTkButton(self.trace_actions_frame, text='Capture Trace')
        self.capture_trace_button.grid(row=0, column=0, padx=2, pady=2, sticky='sw')

        self.save_trace_data_button = ctk.CTkButton(self.trace_actions_frame, text='Save Trace Data')
        self.save_trace_data_button.grid(row=0, column=1, padx=2, pady=2, sticky='sw')

        self.save_trace_plot_button = ctk.CTkButton(self.trace_actions_frame, text='Save Graph (png)')
        self.save_trace_plot_button.grid(row=0, column=2, padx=2, pady=2, sticky='sw')


        # ------------------------------------------------- Dynamic Graph ----------------------------------------------

        self.graph = DynamicGraphWidget(self, figsize=(10, 5), x_label='Samples', y_label='ADC Counts', title='Scope')
        self.graph.grid(row=1, column=1, padx=2, pady=2)
        self.graph.set_x_range((0, self._trace_length))

        self.trigger_position_line = self.graph.ax.axvline(self._trigger_position, color='red', linewidth=2, alpha=0.3)

        # ------------------------------------------------- Viewport Options -------------------------------------------
        self.sub_graph_grid_frame = ctk.CTkFrame(self, fg_color='magenta')
        self.sub_graph_grid_frame.grid(row=2, column=1, padx=2, pady=2, sticky='nsew')

        self.viewport_options_frame = ctk.CTkFrame(self.sub_graph_grid_frame, fg_color='green')
        self.viewport_options_frame.grid(row=0, column=0, padx=2, pady=2, sticky='nsew')

        self.viewport_settings_label = ctk.CTkLabel(self.viewport_options_frame, text='Viewport Settings:', font=ctk.CTkFont(size=12))
        self.viewport_settings_label.grid(row=0, column=0, padx=5, sticky='w')

        # onion skins setting
        self.onion_skins_switch = ctk.CTkSwitch(self.viewport_options_frame, text='Onion Skins', font=ctk.CTkFont(size=12))
        self.onion_skins_switch.grid(row=1, column=0, padx=5, sticky='w')

        self.number_skins_frame = ctk.CTkFrame(self.viewport_options_frame, fg_color='blue')
        self.number_skins_frame.grid(row=2, column=0, padx=5)

        self.number_skins_label = ctk.CTkLabel(self.number_skins_frame, text='# of skins:', font=ctk.CTkFont(size=12))
        self.number_skins_label.grid(row=0, column=0, padx=1, pady=1, sticky='w')

        self.number_skins_options = ctk.CTkOptionMenu(self.number_skins_frame, values=['1', '2', '3', '4', '5'], width=50, height=25)
        self.number_skins_options.grid(row=0, column=1, padx=1, pady=1, sticky='w')
        self.number_skins_options.set('1')

        # generic settings
        self.generic_settings_frame = ctk.CTkFrame(self.viewport_options_frame, fg_color='red')
        self.generic_settings_frame.grid(row=1, column=1, rowspan=2, padx=2, pady=2, sticky='nsew')

        self.graph_grid_switch = ctk.CTkSwitch(self.generic_settings_frame, text='Grid', onvalue=True, offvalue=False,
                                               command=self.set_grid)
        self.graph_grid_switch.grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.graph_grid_switch.select()

        self.trigger_position_line_show = ctk.CTkSwitch(self.generic_settings_frame, text='Trigger Pos', onvalue=True,
                                                        offvalue=False, command=self.toggle_trigger_pos_line)
        self.trigger_position_line_show.grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.trigger_position_line_show.select()


    def update_sampling_interval(self, *args):
        self._sampling_interval = self.sampling_interval_lel.get_numeric_var()
        print(f'Sampling interval changed to: {self._sampling_interval} nanoseconds')

    def update_trace_length(self, value: str):

        print(f'Set trace length to value: {value}')
        self._trace_length = int(value)

        if self._trigger_position > self._trace_length:
            self._trigger_position = self._trace_length

        # update slider attributes
        self.trigger_position_slider.configure(to=self._trace_length, number_of_steps=int(self._trace_length / 16))
        self.trigger_position_slider.set(self._trigger_position)

        # update trigger position entry box
        self._trigger_position_text.set(f'{self._trigger_position}')

        # update trigger position line
        self.trigger_position_line.set_xdata([self._trigger_position, self._trigger_position])
        self.graph.canvas.draw_idle()

    def update_offset(self, *args):
        self._offset = self.offset_lel.get_numeric_var()
        print(f'Offset value set to: {self._offset} units')

    def update_trigger_position(self, value):
        # slider method
        self._trigger_position = int(value)
        print(f'Trigger Position Changed to: {self._trigger_position}')

        # update entry_box
        self._trigger_position_text.set(f'{self._trigger_position}')

        # update trigger position line
        self.trigger_position_line.set_xdata([self._trigger_position, self._trigger_position])
        self.graph.canvas.draw_idle()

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

        # update trigger position line
        self.trigger_position_line.set_xdata([self._trigger_position, self._trigger_position])
        self.graph.canvas.draw_idle()

        # focus away form entry box
        self.focus()

    def toggle_fast_filter_settings(self):
        if self.slow_filter_enable.get() == 'normal' and self.fast_filter_enable.get() == 'normal':
            self.slow_filter_enable.deselect()
            self.toggle_slow_filter_settings()

        setting = self.fast_filter_enable.get()
        print(f"Set fast filter settings to '{setting}'")
        self.ff_thresh_lel.set_state(setting)
        self.ff_rise_lel.set_state(setting)
        self.ff_fall_lel.set_state(setting)
        self.ff_flat_lel.set_state(setting)

    def toggle_slow_filter_settings(self):
        if self.fast_filter_enable.get() == 'normal' and self.slow_filter_enable.get() == 'normal':
            self.fast_filter_enable.deselect()
            self.toggle_fast_filter_settings()

        setting = self.slow_filter_enable.get()
        print(f"Set slow filter settings to '{setting}'")
        self.sf_thresh_lel.set_state(setting)
        self.sf_rise_lel.set_state(setting)
        self.sf_fall_lel.set_state(setting)
        self.sf_flat_lel.set_state(setting)

    def set_grid(self):
        self.graph.ax.grid(self.graph_grid_switch.get())
        self.graph.canvas.draw_idle()

    def toggle_trigger_pos_line(self):
        self.trigger_position_line.set_visible(self.trigger_position_line_show.get())
        self.graph.canvas.draw_idle()


if __name__ == "__main__":
    app_width_default = 1400
    app_height_default = 800

    root = ctk.CTk()

    root.title("Trace Page Test")
    root.geometry(f'{app_width_default}x{app_height_default}')

    page = TracePage(root)  # <-Frame holds everything
    page.pack(side='top', fill='y', expand=True)    # place in main app differently

    root.mainloop()







