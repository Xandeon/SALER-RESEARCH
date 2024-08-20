
# Benjamin Waters | CSM SALER Research | 8/16/2024

import tkinter as tk
import customtkinter as ctk
import numpy as np
import argparse
import math
import time
from GraphWidgets import DynamicGraphWidget, StaticGraphWidget
from LabelEntryLabel import LabelEntryLabelWidget
from ChannelFilter import ChannelFilterWidget
from SliderEntry import SliderEntryWidget
from tkinter import filedialog
from matplotlib import colormaps

from TimestampPrint import timestamped_print, init_timestamp
import PipeManager2
from PipeManager2 import ValidateResponse
from SignalProcessing import savitzky_golay_smooth, normalized_box_blur_smooth
from scipy import fft
import pyqtgraph as pg

from MenuBar3 import *

from GraphWidgets2 import GraphFrame, CustomInfiniteLine


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("themes/shego.json")
mpl_theme = "themes/basic_dark.mplstyle"
init_timestamp(1, 0)

class TracePage(ctk.CTkFrame):

    def __init__(self, parent, pipe_manager: PipeManager2.PipeManager, num_detectors=1):
        super().__init__(parent)
        self.parent = parent
        self.pipe = pipe_manager  # <-------- must be passed a valid and setup pipe manager from outside
        # vars -------------------------------------

        self.configure(border_width=1, corner_radius=0)

        self._sampling_interval = 20  # nanoseconds
        self._trace_length = 4096
        self._offset = 512

        self._trigger_position = 512
        self.trigger_position_line_color = 'red'

        self._ff_thresh = 0.0
        self._ff_rise = 0.1  # microseconds, trigger_peaking_time
        self._ff_flat = 0.0  # gap time,     trigger_gap_time
        self._ff_fall = 0.001  # Todo change to max width
        self.ff_filter_time = [0]
        self.ff_filter_points = [0]

        self._sf_thresh = 0.0  # eV ?
        self._sf_rise = 1.0  # peaking_time
        self._sf_flat = 0.060  # gap_time, minimum_gap_time
        self._sf_fall = 10.0  # decay_time
        self.sf_filter_time = [0]
        self.sf_filter_points = [0]

        self._num_detectors = num_detectors  # todo get form ini or __init__ var
        self._num_channels = self._num_detectors * 32
        self.channel_colors = [
            "#FF0000",  # Bright Red
            "#FFA500",  # Vivid Orange
            "#FFFF00",  # Neon Yellow
            "#32CD32",  # Lime Green
            "#0000FF",  # Electric Blue
            "#FF1493",  # Deep Pink
            "#9400D3",  # Bright Purple
            "#40E0D0",  # Turquoise
            "#FF6347",  # Tomato Red
            "#FFD700",  # Gold
            "#00FF00",  # Bright Green
            "#4B0082",  # Indigo
            "#FFC0CB",  # Pink
            "#800080",  # Purple
            "#00FFFF",  # Aqua
            "#FF4500",  # Orange Red
            "#BA55D3",  # Medium Orchid
            "#F08080",  # Light Coral
            "#00008B",  # Dark Blue
            "#FFDAB9",  # Peach Puff
            "#B22222",  # Firebrick
            "#8A2BE2",  # Blue Violet
            "#FFDEAD",  # Navajo White
            "#00BFFF",  # Deep Sky Blue
            "#696969",  # Dim Gray
            "#1E90FF",  # Dodger Blue
            "#D2691E",  # Chocolate
            "#E6E6FA",  # Lavender
            "#7FFF00",  # Chartreuse
            "#FFFACD",  # Lemon Chiffon
            "#ADD8E6",  # Light Blue
            "#F0E68C"  # Khaki
            "#FF0000",  # Bright Red
            "#FFA500",  # Vivid Orange
            "#FFFF00",  # Neon Yellow
            "#32CD32",  # Lime Green
            "#0000FF",  # Electric Blue
            "#FF1493",  # Deep Pink
            "#9400D3",  # Bright Purple
            "#40E0D0",  # Turquoise
            "#FF6347",  # Tomato Red
            "#FFD700",  # Gold
            "#00FF00",  # Bright Green
            "#4B0082",  # Indigo
            "#FFC0CB",  # Pink
            "#800080",  # Purple
            "#00FFFF",  # Aqua
            "#FF4500",  # Orange Red
            "#BA55D3",  # Medium Orchid
            "#F08080",  # Light Coral
            "#00008B",  # Dark Blue
            "#FFDAB9",  # Peach Puff
            "#B22222",  # Firebrick
            "#8A2BE2",  # Blue Violet
            "#FFDEAD",  # Navajo White
            "#00BFFF",  # Deep Sky Blue
            "#696969",  # Dim Gray
            "#1E90FF",  # Dodger Blue
            "#D2691E",  # Chocolate
            "#E6E6FA",  # Lavender
            "#7FFF00",  # Chartreuse
            "#FFFACD",  # Lemon Chiffon
            "#ADD8E6",  # Light Blue
            "#F0E68C"  # Khaki
            "#FF0000",  # Bright Red
            "#FFA500",  # Vivid Orange
            "#FFFF00",  # Neon Yellow
            "#32CD32",  # Lime Green
            "#0000FF",  # Electric Blue
            "#FF1493",  # Deep Pink
            "#9400D3",  # Bright Purple
            "#40E0D0",  # Turquoise
            "#FF6347",  # Tomato Red
            "#FFD700",  # Gold
            "#00FF00",  # Bright Green
            "#4B0082",  # Indigo
            "#FFC0CB",  # Pink
            "#800080",  # Purple
            "#00FFFF",  # Aqua
            "#FF4500",  # Orange Red
            "#BA55D3",  # Medium Orchid
            "#F08080",  # Light Coral
            "#00008B",  # Dark Blue
            "#FFDAB9",  # Peach Puff
            "#B22222",  # Firebrick
            "#8A2BE2",  # Blue Violet
            "#FFDEAD",  # Navajo White
            "#00BFFF",  # Deep Sky Blue
            "#696969",  # Dim Gray
            "#1E90FF",  # Dodger Blue
            "#D2691E",  # Chocolate
            "#E6E6FA",  # Lavender
            "#7FFF00",  # Chartreuse
            "#FFFACD",  # Lemon Chiffon
            "#ADD8E6",  # Light Blue
            "#F0E68C"  # Khaki
            "#FF0000",  # Bright Red
            "#FFA500",  # Vivid Orange
            "#FFFF00",  # Neon Yellow
            "#32CD32",  # Lime Green
            "#0000FF",  # Electric Blue
            "#FF1493",  # Deep Pink
            "#9400D3",  # Bright Purple
            "#40E0D0",  # Turquoise
            "#FF6347",  # Tomato Red
            "#FFD700",  # Gold
            "#00FF00",  # Bright Green
            "#4B0082",  # Indigo
            "#FFC0CB",  # Pink
            "#800080",  # Purple
            "#00FFFF",  # Aqua
            "#FF4500",  # Orange Red
            "#BA55D3",  # Medium Orchid
            "#F08080",  # Light Coral
            "#00008B",  # Dark Blue
            "#FFDAB9",  # Peach Puff
            "#B22222",  # Firebrick
            "#8A2BE2",  # Blue Violet
            "#FFDEAD",  # Navajo White
            "#00BFFF",  # Deep Sky Blue
            "#696969",  # Dim Gray
            "#1E90FF",  # Dodger Blue
            "#D2691E",  # Chocolate
            "#E6E6FA",  # Lavender
            "#7FFF00",  # Chartreuse
            "#FFFACD",  # Lemon Chiffon
            "#ADD8E6",  # Light Blue
            "#F0E68C"  # Khaki
        ]

        # trace stuff
        self._traces = None
        self._most_recent_timestamp = None
        self.smoothing = False
        self._smooth_traces = None
        self.smoothing_filter = savitzky_golay_smooth

        # onion skins
        self.onion_skins = False
        self.number_onion_skins = 1
        self.onion_traces = []

        self.filter_preview_resolution = 1000
        self.filter_preview_line_color = '#00FB00'

        self.frame_padding = 2
        self.side_bar_x_pad = 8

        # ------------------------------------------------ Tool Bar (1,0) ----------------------------------------------

        # tcb
        self.trace_side_bar = ctk.CTkScrollableFrame(self, corner_radius=0, width=260)
        self.trace_side_bar.pack(side='left', anchor='nw', padx=self.frame_padding, pady=self.frame_padding, fill='y')

        # ---------------------------------------- Trace Settings

        self.trace_settings_label = ctk.CTkLabel(self.trace_side_bar, text='Trace Settings:')
        self.trace_settings_label.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        self.sampling_interval_lel = LabelEntryLabelWidget(self.trace_side_bar, "Sampling Interval", "ns",
                                                           def_value=20.0, min_value=20, max_value=100000000, step_size=20,
                                                           global_padding=1, entry_width=60,
                                                           command=self.update_sampling_interval)
        self.sampling_interval_lel.pack(side='top', anchor='w', padx=8, pady=self.frame_padding)

        # trace length setting
        self.tcb_frame2 = ctk.CTkFrame(self.trace_side_bar)
        self.tcb_frame2.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        self.trace_length_label = ctk.CTkLabel(self.tcb_frame2, text='Trace Length:')
        self.trace_length_label.grid(row=0, column=0, padx=1)

        self.trace_length_options = ctk.CTkOptionMenu(self.tcb_frame2,
                                                      values=['128', '256', '1024', '2048', '4096', '8192'],
                                                      command=self.update_trace_length, width=60, height=25, anchor='w')
        self.trace_length_options.grid(row=0, column=1, padx=5)
        self.trace_length_options.set('4096')

        self.trace_length_units = ctk.CTkLabel(self.tcb_frame2, text='samples')
        self.trace_length_units.grid(row=0, column=2)

        # offset setting
        self.offset_lel = LabelEntryLabelWidget(self.trace_side_bar, "Offset:", 'units',
                                                def_value=512.0,
                                                min_value=128,
                                                max_value=3968,
                                                step_size=64, entry_width=60,
                                                command=self.update_offset)
        self.offset_lel.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        # --------------------------------------------------- Trigger Settings

        self.trigger_settings_label = ctk.CTkLabel(self.trace_side_bar, text='Trigger Settings:')
        self.trigger_settings_label.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        # enable button
        self.trigger_enable_switch = ctk.CTkSwitch(self.trace_side_bar, text='Enable Trigger', command=self.toggle_trigger_enable)
        self.trigger_enable_switch.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)
        self.trigger_enable_switch.select()  # default on

        # # trigger position slider
        self.trigger_position_label = ctk.CTkLabel(self.trace_side_bar, text='Trigger Position:')
        self.trigger_position_label.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        self.trigger_position_sl = SliderEntryWidget(self.trace_side_bar,
                                                     slider_width=150,
                                                     slider_default=self._trigger_position,
                                                     slider_from=0,
                                                     slider_to=(self._trace_length - 16),
                                                     slider_step_size=16,
                                                     entry_width=60,
                                                     command=self.update_trigger_position,
                                                     release_command=self.update_trigger_position_backend)
        self.trigger_position_sl.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        # ------------------------------------------------- Filter Settings --------------------------------------------
        self.filter_settings_label = ctk.CTkLabel(self.trace_side_bar, text="Filter Settings:")
        self.filter_settings_label.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        self.tcb_frame5 = ctk.CTkFrame(self.trace_side_bar)
        self.tcb_frame5.pack(side='top', anchor='w', padx=self.side_bar_x_pad, pady=self.frame_padding)

        # todo load filter settings from ini
        # fast filter settings
        self.fast_filter_frame = ctk.CTkFrame(self.tcb_frame5, width=120)
        self.fast_filter_frame.grid(row=0, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        self.fast_filter_enable = ctk.CTkSwitch(self.fast_filter_frame, text='Fast', onvalue='normal',
                                                offvalue='disabled',
                                                command=self.toggle_fast_filter_settings)
        self.fast_filter_enable.grid(row=0, column=0, padx=0.5, sticky='w')

        self.ff_thresh_lel = LabelEntryLabelWidget(self.fast_filter_frame, 'Threshold:', '', def_value=self._ff_thresh,
                                                   min_value=0.0,
                                                   max_value=1000.0, state=self.fast_filter_enable.get(),
                                                   command=self.update_fast_filter_settings)
        self.ff_thresh_lel.grid(row=1, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        self.ff_rise_lel = LabelEntryLabelWidget(self.fast_filter_frame, 'Rise \u03C4', 'us', def_value=self._ff_rise,
                                                 min_value=0.0,
                                                 max_value=1000.0, state=self.fast_filter_enable.get(),
                                                 command=self.update_fast_filter_settings)
        self.ff_rise_lel.grid(row=2, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        self.ff_flat_lel = LabelEntryLabelWidget(self.fast_filter_frame, 'Flat \u03C4', 'us', def_value=self._ff_flat,
                                                 min_value=0.0,
                                                 max_value=1000.0, state=self.fast_filter_enable.get(),
                                                 command=self.update_fast_filter_settings)
        self.ff_flat_lel.grid(row=3, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')


        # slow filter settings
        self.slow_filter_frame = ctk.CTkFrame(self.tcb_frame5, width=120)
        self.slow_filter_frame.grid(row=0, column=1, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        self.slow_filter_enable = ctk.CTkSwitch(self.slow_filter_frame, text='Slow', onvalue='normal',
                                                offvalue='disabled',
                                                command=self.toggle_slow_filter_settings)
        self.slow_filter_enable.grid(row=0, column=0, padx=0.5, sticky='w')

        self.sf_thresh_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Threshold:', '', def_value=self._sf_thresh,
                                                   min_value=0.0,
                                                   max_value=1000.0, state=self.slow_filter_enable.get(),
                                                   command=self.update_slow_filter_settings)
        self.sf_thresh_lel.grid(row=1, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        self.sf_rise_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Rise \u03C4', 'us', def_value=self._sf_rise,
                                                 min_value=0.0,
                                                 max_value=1000.0, state=self.slow_filter_enable.get(),
                                                 command=self.update_slow_filter_settings)
        self.sf_rise_lel.grid(row=2, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        self.sf_flat_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Flat \u03C4', 'us', def_value=self._sf_flat,
                                                 min_value=0.0,
                                                 max_value=1000.0, state=self.slow_filter_enable.get(),
                                                 command=self.update_slow_filter_settings)
        self.sf_flat_lel.grid(row=3, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        self.sf_fall_lel = LabelEntryLabelWidget(self.slow_filter_frame, 'Fall \u03C4', 'us', def_value=self._sf_fall,
                                                 min_value=0.0,
                                                 max_value=1000.0, state=self.slow_filter_enable.get(),
                                                 command=self.update_slow_filter_settings)
        self.sf_fall_lel.grid(row=4, column=0, padx=self.frame_padding, pady=self.frame_padding, sticky='nsew')

        # ------------------------------------------------- Trace Action Buttons ---------------------------------------

        self.frame2 = ctk.CTkFrame(self)
        self.frame2.pack(side='left', anchor='nw', padx=self.frame_padding, pady=self.frame_padding, expand=True, fill='both')
        self.frame2.pack_propagate(True)

        self.trace_actions_frame = ctk.CTkFrame(self.frame2)
        self.trace_actions_frame.pack(side='top', anchor='nw', padx=self.frame_padding, pady=self.frame_padding)

        self.capture_trace_button = ctk.CTkButton(self.trace_actions_frame, text='Capture Trace',
                                                  command=self.capture_trace)
        self.capture_trace_button.grid(row=0, column=0, padx=2, pady=2, sticky='sw')

        self.save_trace_data_button = ctk.CTkButton(self.trace_actions_frame, text='Save Trace Data', command=self.save_trace_data)
        self.save_trace_data_button.grid(row=0, column=1, padx=2, pady=2, sticky='sw')

        self.save_trace_plot_button = ctk.CTkButton(self.trace_actions_frame, text='Save Graph (png)', command=self.save_trace_plot)
        self.save_trace_plot_button.grid(row=0, column=2, padx=2, pady=2, sticky='sw')

        # ------------------------------------------------- Dynamic Graph ----------------------------------------------

        # channel_filter
        self.channel_search = ChannelFilterWidget(self.frame2, num_detectors=self._num_detectors,
                                                  command=self.update_graph_lines)  # todo get this value from backend
        self.channel_search.pack(side='top', anchor='nw', padx=self.frame_padding, pady=self.frame_padding)

        self.graph = GraphFrame(self.frame2, width=1200, height=500)
        self.graph.pack(side='top', expand=True, fill='both', padx=15, pady=15)
        self.winfo_toplevel().wm_attributes("-transparentcolor", "#111111") # makes drawing over the plot possible

        self.tp_line = CustomInfiniteLine(self.graph, angle=90, movable=False,
                                       pen=pg.mkPen(color='r', width=2),
                                       hoverPen=pg.mkPen(color='b', width=2),
                                       bounds=[0, 8192],
                                       span=(-3000, 8000))
        self.graph.graph_handle.plot_widget.addItem(self.tp_line)
        self.tp_line.setPos(128)
        self.graph.graph_handle.plot_widget.setXRange(0, 4096)


        # self.graph = DynamicGraphWidget(self, figsize=(15, 8), x_label='Samples', y_label='ADC Counts', title='Scope',
        #                                 theme_path=mpl_theme)
        # self.graph.grid(row=2, column=1, padx=2, pady=2)
        # self.graph.set_x_range((0, self._trace_length))

        # self.trigger_position_line = self.graph.ax.axvline(self._trigger_position,
        #                                                    color=self.trigger_position_line_color,
        #                                                    linewidth=2, alpha=0.7)

        # ------------------------------------------------- Viewport Options -------------------------------------------
        self.sub_graph_grid_frame = ctk.CTkFrame(self.frame2)
        self.sub_graph_grid_frame.pack(side='top', anchor='nw', padx=self.frame_padding, pady=self.frame_padding, fill='x')

        self.viewport_options_frame = ctk.CTkFrame(self.sub_graph_grid_frame)
        self.viewport_options_frame.grid(row=0, column=0, padx=self.frame_padding, pady=self.frame_padding,
                                         sticky='nsew')

        self.viewport_settings_label = ctk.CTkLabel(self.viewport_options_frame, text='Viewport Settings:')
        self.viewport_settings_label.grid(row=0, column=0, padx=5, sticky='w')

        # onion skins setting
        self.onion_skins_switch = ctk.CTkSwitch(self.viewport_options_frame, text='Onion Skins', command=self.toggle_onion_skins)
        self.onion_skins_switch.grid(row=1, column=0, padx=5, sticky='w')


        # generic settings
        self.generic_settings_frame = ctk.CTkFrame(self.viewport_options_frame)
        self.generic_settings_frame.grid(row=1, column=1, rowspan=2, padx=self.frame_padding, pady=self.frame_padding,
                                         sticky='nsew')

        self.graph_grid_switch = ctk.CTkSwitch(self.generic_settings_frame, text='Grid', onvalue=True, offvalue=False,
                                               command=self.set_grid)
        self.graph_grid_switch.grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.graph_grid_switch.select()

        self.trigger_position_line_show = ctk.CTkSwitch(self.generic_settings_frame, text='Trigger Line', onvalue=True,
                                                        offvalue=False, command=self.toggle_trigger_pos_line)
        self.trigger_position_line_show.grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.trigger_position_line_show.select()

        # smoothing settings:
        self.smoothing_settings_frame = ctk.CTkFrame(self.viewport_options_frame)
        self.smoothing_settings_frame.grid(row=1, column=3, padx=self.frame_padding, pady=self.frame_padding,
                                           sticky='nsew')

        self.smoothing_switch = ctk.CTkSwitch(self.smoothing_settings_frame, text='Visual Smoothing', onvalue=True,
                                              offvalue=False, command=self.toggle_smoothing)
        self.smoothing_switch.grid(row=0, column=0, padx=5, pady=2, sticky='w')
        # todo method picker

    def update_sampling_interval(self, *args):
        self._sampling_interval = self.sampling_interval_lel.get_numeric_var()
        timestamped_print(
            f'<update_sampling_interval> frontend: Sampling interval changed to: {self._sampling_interval} nanoseconds')

    def update_trace_length(self, value: str):
        # try backend:
        temp_value = int(value)

        if temp_value == self._trace_length:
            return  # value the same as before

        timestamped_print(f"<update_trace_length>: Attempting to set parameter TRACELEN to {value}")

        try:
            resp = pipes.set_parameter_value_task(detChan=0, name="TRACELEN",
                                                  value=temp_value)  # todo throw better excepetions from command handler
            reset_flag, err = ValidateResponse(resp, "<update_trace_len>")
            if reset_flag:
                self.trace_length_options.set(self._trace_length.__str__())
                return
        except Exception as e:  # todo update lazy exception handler
            timestamped_print(f"<update_trace_len>: Error communicating with backend: {e}")
            return

        # update frontend if response worked
        timestamped_print(f'<update_trace_length> backend: Successfully set trace length to value: {temp_value}')
        self._trace_length = int(temp_value)

        if self._trigger_position > self._trace_length:
            self._trigger_position = self._trace_length

        # update slider attributes
        self.trigger_position_sl.configure_slider(to=(self._trace_length - 16),
                                                  number_of_steps=int(self._trace_length / 16))
        self.trigger_position_sl.set(self._trigger_position)

        self.trigger_position_sl.do_release_command()  # update trigger position slider

        # update trigger position line
        self.tp_line.setPos(self._trigger_position)

    def update_offset(self, *args):
        temp_value = self.offset_lel.get_numeric_var()

        if temp_value == self._offset:
            return  # value is the same as before

        timestamped_print(f'<update_offset>: Attempting to set offset to {temp_value}')

        try:
            resp = pipes.adjust_offset_task_command(detChan=0, offset=temp_value)
            reset_flag, err = ValidateResponse(resp, "<update_offset>")
            if reset_flag:
                self.offset_lel.set_numeric_var(self._offset.__str__())
                return
        except Exception as e:
            timestamped_print(f"<update_offset>: error communicating with backend {e}")
            return

        timestamped_print(f"<update_offset>: backend successfully updated the offset to {temp_value} ")
        # update the frontend
        self._offset = temp_value
        timestamped_print(f'<update_offset> frontend: offset value set to: {self._offset} units')

    def update_trigger_position(self, *args):
        # purely visual, does not update backend until the slider is released
        # slider method

        temp_value = int(args[0])

        if temp_value == self._trigger_position:
            return

        timestamped_print(f'<update_trigger_position> frontend: Trigger Position Changed to: {temp_value}')

        # update trigger position line
        self.tp_line.setPos(temp_value)

    def update_trigger_position_backend(self, *args):
        # updates when slider is released
        temp_value = int(args[0]) / 16  # handel needs this in adc units
        timestamped_print(
            f"<update_trigger_position_backend>: Attempting to update trigger position to: {temp_value * 16} (adc_units)")

        if temp_value == self._trigger_position:
            return  # value not changed

        try:
            resp = pipes.set_acquisition_value_task_command(0, "trace_trigger_position", value=temp_value)
            reset_flag, err = ValidateResponse(resp, "<update_trigger_position_backend>")
            if reset_flag:
                self.trigger_position_sl.set(self._trigger_position)
                self.tp_line.setPos(self._trigger_position)
                return

        except Exception as e:
            timestamped_print(f"<update_trigger_position_backend>: error communicating with backend {e}")
            return

        timestamped_print(
            f"<update_trigger_position_backend>: successfully updated trigger position to: {temp_value * 16} (adc_units)")
        self._trigger_position = temp_value * 16

    def toggle_trigger_enable(self, *args):
        trigena = 1 if self.trigger_enable_switch.get() else 0

        # do the backend setting
        resp = []
        try:
            for module in range(self._num_detectors):

                resp.append(pipes.set_parameter_value_task(detChan=(module * 32), name="TRIGENA", value=trigena))
                reset_flag, err = ValidateResponse(resp[module], "<toggle_trigger_enable>")
                if reset_flag:
                    timestamped_print(f"<toggle_trigger_enable>: backend errors: {err}")
                    return

                resp.append(pipes.set_acquisition_value_task_command(detChan=(module * 32), name="trace_trigger_enable", value=trigena))
                reset_flag, err = ValidateResponse(resp[module], "<toggle_trigger_enable>")
                if reset_flag:
                    timestamped_print(f"<toggle_trigger_enable>: backend errors: {err}")
                    return

        except Exception as e:
            timestamped_print(f"<toggle_trigger_enable>: Error communicating with backend: {e}")
            return

    def toggle_fast_filter_settings(self):
        if self.slow_filter_enable.get() == 'normal' and self.fast_filter_enable.get() == 'normal':
            self.slow_filter_enable.deselect()
            self.toggle_slow_filter_settings()

        setting = self.fast_filter_enable.get()
        timestamped_print(f"<toggle_fast_filter_settings> frontend: Set fast filter settings to '{setting}'")
        self.ff_thresh_lel.set_state(setting)
        self.ff_rise_lel.set_state(setting)
        # self.ff_fall_lel.set_state(setting)
        self.ff_flat_lel.set_state(setting)

        # update backend

        setting_name = "trigger_threshold"
        value = self._ff_thresh if self.fast_filter_enable.get() == 'normal' else 0
        # do the backend setting
        resp = []
        try:
            for module in range(self._num_detectors):
                resp.append(pipes.set_acquisition_value_task_command(detChan=(module * 32), name=setting_name,
                                                                     value=value))
                reset_flag, err = ValidateResponse(resp[module], "<toggle_fast_filter_settings>")
                if reset_flag:
                    timestamped_print(f"<toggle_fast_filter_settings>: backend errors: {err}")
                    return

        except Exception as e:
            timestamped_print(f"<toggle_fast_filter_settings>: Error communicating with backend: {e}")
            return

        self.ff_thresh_lel.set_numeric_var(resp[0].return_value) # todo figure out the mutli card difference issue

    def toggle_slow_filter_settings(self):
        if self.fast_filter_enable.get() == 'normal' and self.slow_filter_enable.get() == 'normal':
            self.fast_filter_enable.deselect()
            self.toggle_fast_filter_settings()

        setting = self.slow_filter_enable.get()
        timestamped_print(f"<toggle_slow_filter_settings> frontend: Set slow filter settings to '{setting}'")
        self.sf_thresh_lel.set_state(setting)
        self.sf_rise_lel.set_state(setting)
        self.sf_fall_lel.set_state(setting)
        self.sf_flat_lel.set_state(setting)

        setting_name = "energy_threshold"
        value = self._sf_thresh if self.slow_filter_enable.get() == 'normal' else 0 # this is a way to change the variable, the users frontend setting is still stored.

        # do the backend setting
        resp = []
        try:
            for module in range(self._num_detectors):
                resp.append(pipes.set_acquisition_value_task_command(detChan=(module * 32), name=setting_name,
                                                                     value=value))
                reset_flag, err = ValidateResponse(resp[module], "<toggle_fast_filter_settings>")
                if reset_flag:
                    timestamped_print(f"<toggle_fast_filter_settings>: backend errors: {err}")
                    return

        except Exception as e:
            timestamped_print(f"<toggle_fast_filter_settings>: Error communicating with backend: {e}")
            return

        self.sf_thresh_lel.set_numeric_var(resp[0].return_value)

    def set_grid(self):
        setting = self.graph_grid_switch.get()
        self.graph.graph_handle.plot_widget.showGrid(x=setting, y=setting)

    def toggle_trigger_pos_line(self):
        if self.trigger_position_line_show.get():
            self.tp_line.show()
        else:
            self.tp_line.hide()

    def update_fast_filter_settings(self, *args):

        # get the setting that actually needs to change
        if self._ff_thresh != self.ff_thresh_lel.get_numeric_var():
            temp_value = self.ff_thresh_lel.get_numeric_var()
            setting_name = "trigger_threshold"
            timestamped_print(f"Attempting to update {setting_name} to {temp_value}")
            if_success_value = ['_ff_thresh']           # store string of attribute name
            lel = [self.ff_thresh_lel]                  # this is the stupidest way ever to get a pointers
        elif self._ff_rise != self.ff_rise_lel.get_numeric_var():
            temp_value = self.ff_rise_lel.get_numeric_var()
            setting_name = "trigger_peaking_time"
            timestamped_print(f"Attempting to update {setting_name} to {temp_value}")
            if_success_value = ['_ff_rise']
            lel = [self.ff_rise_lel]
        elif self._ff_flat != self.ff_flat_lel.get_numeric_var():
            temp_value = self.ff_flat_lel.get_numeric_var()
            setting_name = "trigger_gap_time"
            timestamped_print(f"Attempting to update {setting_name} to {temp_value}")
            if_success_value = ['_ff_flat']
            lel = [self.ff_flat_lel]
        else:
            timestamped_print("<update_fast_filter_settings>: No detected changes to variables")
            return

        if (if_success_value is None) or (temp_value is None) or (setting_name is None) or (lel is None):
            timestamped_print("<update_fast_filter_settings>: There was an issue getting ready for a variable setting task")
            return

        # do the backend setting
        # todo this kind of variable setting could be generalized even further
        resp = []
        try:
            for module in range(self._num_detectors):
                resp.append(pipes.set_acquisition_value_task_command(detChan=(module*32), name=setting_name, value=temp_value))
                reset_flag, err = ValidateResponse(resp[module], "<update_fast_filter_settings>")
                if reset_flag:
                    timestamped_print(f"<update_fast_filter_settings>: backend errors: {err}")
                    lel[0].set_numeric_var(getattr(self, if_success_value[0]))   # reset the lel of interest
                    return
        except Exception as e:
            timestamped_print(f"<update_fast_filter_settings>: Error communicating with backend: {e}")
            return

        timestamped_print(f"<update_fast_filter_settings>: Successfully updated backend filter \u03C4 setting {setting_name}")
        new_value = resp[0].return_value
        setattr(self, if_success_value[0], new_value)  # update the class variable
        lel[0].set_numeric_var(new_value)    # update what the gui says to what the backend returned
        # todo figure out what to do when different cards set the variable differently

        timestamped_print(
            f"<update_fast_filter_settings> frontend: Fast Filter Settings Updated: Thresh={self._ff_thresh}, Rise={self._ff_rise}, Flat={self._ff_flat}, Fall={self._ff_fall}")
        return

    def update_slow_filter_settings(self, *args):

        if self._sf_thresh != self.sf_thresh_lel.get_numeric_var():
            temp_value = self.sf_thresh_lel.get_numeric_var()
            setting_name = "energy_threshold"
            timestamped_print(f"Attempting to update {setting_name} to {temp_value}")
            if_success_value = ['_sf_thresh']  # store string of attribute name
            lel = [self.sf_thresh_lel]  # this is the stupidest way ever to get a pointers
        elif self._sf_rise != self.sf_rise_lel.get_numeric_var():
            temp_value = self.sf_rise_lel.get_numeric_var()
            setting_name = "peaking_time"
            timestamped_print(f"Attempting to update {setting_name} to {temp_value}")
            if_success_value = ['_sf_rise']
            lel = [self.sf_rise_lel]
        elif self._sf_flat != self.sf_flat_lel.get_numeric_var():
            temp_value = self.sf_flat_lel.get_numeric_var()
            setting_name = "minimum_gap_time"
            timestamped_print(f"Attempting to update {setting_name} to {temp_value}")
            if_success_value = ['_sf_flat']
            lel = [self.sf_flat_lel]
        elif self._sf_fall != self.sf_fall_lel.get_numeric_var():
            temp_value = self.sf_fall_lel.get_numeric_var()
            setting_name = "decay_time"
            timestamped_print(f"Attempting to update {setting_name} to {temp_value}")
            if_success_value = ['_sf_fall']
            lel = [self.sf_fall_lel]
        else:
            timestamped_print("<update_slow_filter_settings>: No detected changes to variables")
            return

        if (if_success_value is None) or (temp_value is None) or (setting_name is None) or (lel is None):
            timestamped_print(
                "<update_slow_filter_settings>: There was an issue getting ready for a variable setting task")
            return

        # do the backend setting
        resp = []
        try:
            for module in range(self._num_detectors):
                resp.append(pipes.set_acquisition_value_task_command(detChan=(module * 32), name=setting_name,
                                                                     value=temp_value))
                reset_flag, err = ValidateResponse(resp[module], "<update_slow_filter_settings>")
                if reset_flag:
                    timestamped_print(f"<update_slow_filter_settings>: backend errors: {err}")
                    lel[0].set_numeric_var(getattr(self, if_success_value[0]))  # reset the lel of interest
                    return
        except Exception as e:
            timestamped_print(f"<update_slow_filter_settings>: Error communicating with backend: {e}")
            return

        timestamped_print(
            f"<update_slow_filter_settings>: Successfully updated backend filter \u03C4 setting {setting_name}")
        new_value = resp[0].return_value
        setattr(self, if_success_value[0], new_value)  # update the class variable
        lel[0].set_numeric_var(new_value)  # update what the GUI says to what the backend returned
        # TODO: figure out what to do when different cards set the variable differently

        timestamped_print(
            f"<update_slow_filter_settings> frontend: Slow Filter Settings Updated: Thresh={self._sf_thresh}, Rise={self._sf_rise}, Flat={self._sf_flat}, Fall={self._sf_fall}")
        return

    def get_channel_color(self, channel: int):
        min_val = 0
        max_val = self._num_channels

        if not (min_val <= channel < max_val):
            timestamped_print("<get_channel_color>: Channel out of bounds")

        cmap = colormaps['gist_rainbow']
        norm_value = (channel - min_val) / (max_val - min_val)

        return cmap(norm_value)

    def update_graph_lines(self, *args):

        if self._traces is not None:                    # todo fix the goofy ass logic of this function
            indexes = self.channel_search.get_index_list()
            timestamped_print(f"<update_graph_lines>: indexes: {indexes}")

            if self.smoothing:
                new_lines = [self._smooth_traces[i] for i in indexes]
            else:
                new_lines = [self._traces[i] for i in indexes]
            colors = [self.get_channel_color(i) for i in indexes]

            domain = np.arange(1, len(new_lines[0]) + 1)

            # self.graph.graph_handle.clear_lines()

            # draw lines
            for line, color in zip(new_lines, colors):
                np_line = np.array(line) # line is still some protobuf thing
                pen = pg.mkPen(color=color, width=0.5)
                print(f"Adding line with domain {domain} len{len(domain)} and np_line {np_line} len{len(np_line)} with color {color}")
                self.graph.graph_handle.add_line(domain, np_line, pen=pen, name="Trace")
                # self.graph.cq.put_nowait({'method': self.graph.graph_handle.add_line,
                #                           'args': [domain, np_line],
                #                           'kwargs': {'pen': pen}
                #                           })

            # draw onion skins
            if self.onion_skins and (len(indexes) == 1):
                if len(self.onion_traces) > self.number_onion_skins:
                    onion_color = self.get_channel_color(indexes[0])
                    self.graph.graph_handle.add_line(domain.tolist(), self.onion_traces[0][indexes[0]], pen=pg.mkPen(color=onion_color, width=2))


    def toggle_smoothing(self):
        self.smoothing = self.smoothing_switch.get()
        if self.smoothing:
            self.smooth_lines()  # make sure the smooth traces are up to date
        self.update_graph_lines()

    # todo add diagnostic for smoothing
    def smooth_lines(self):
        if self._traces is not None:
            self._smooth_traces = []
            for trace in self._traces:
                self._smooth_traces.append(self.smoothing_filter(trace))

    def capture_trace(self):
        timestamped_print("<capture_trace> frontend: running trace task")
        resp = []
        try:
            resp = pipes.trace_task_command(detChan=0, sampling_interval=int(self._sampling_interval))
            reset_flag, err = ValidateResponse(resp, "<capture_trace")
            if reset_flag:
                return
        except Exception as e:
            timestamped_print(f"<capture_trace>: error communicating with backend: {e}")
            return

        self._traces = resp.traces
        self._most_recent_timestamp = resp.timestamp
        if self.smoothing:          # todo put this in switch method
            self.smooth_lines()

        # capture the trace in onion skins
        self.onion_traces.append(resp.traces)
        if len(self.onion_traces) > self.number_onion_skins + 1:
            self.onion_traces.pop(0)

        self.update_graph_lines()

    def save_trace_data(self):

        test_x = np.linspace(0, 6.28, 8192)
        test_y = np.sin(10 * test_x) * np.exp(-1 * test_x)

        for i in range(10):
            self.graph.graph_handle.add_line(test_x * i, test_y, pen=pg.mkPen(color=i))
        # save_file = save_file_dialog(title="Save Raw Trace Data", filetypes=(("CSV files", "*.csv"), ("All files", "*.*")))
        # if save_file:
        #     if not save_file.endswith(".csv"):
        #         save_file += ".csv"
        #     timestamped_print(f"<save_trace_data>: Saving Traces to: {save_file}")
        #
        #     if self._traces is not None:
        #         # todo improve this header when other fields are implemented
        #         header = f"trace_type               adc_trace\n" \
        #                  f"adc offset               {self._offset}\n"\
        #                  f"sampling_interval_ns     {self._sampling_interval}\n" \
        #                  f"trace_length             {self._trace_length}\n" \
        #                  f"num_channels:            {self._num_channels}\n" \
        #                  f"trigger_position_sample  {self._trigger_position}\n"\
        #                  f"timestamp: UTC           {self._most_recent_timestamp}\n"
        #
        #         number_string = ''.join([f'{i:3d},' for i in range(self._num_channels)])[:-1]  # Remove the last comma
        #         full_header = header + number_string
        #
        #         transposed = np.transpose(self._traces)
        #         np.savetxt(save_file, transposed, delimiter=',', header=full_header, comments='', fmt="%d")
        #     else:
        #         timestamped_print("<save_trace_date>: please capture a trace before saving")
        #
        # else:
        #     timestamped_print("<save_trace_date>: File not saved due to dialog error.")

    def save_trace_plot(self):
        save_file = save_file_dialog(title="Save Plot Image",
                                     filetypes=(("png files", "*.png"), ("All files", "*.*")))
        if save_file:
            if not save_file.endswith(".png"):
                save_file += ".png"

            if self._traces is not None:
                timestamped_print(f"<save_trace_plot>: Saving Trace Plot to: {save_file}")
                exporter = pg.exporters.ImageExporter(self.graph.graph_handle.plot_widget.plotItem)
                exporter.export(save_file)

            else:
                timestamped_print("<save_trace_plot>: please capture a trace before saving")
        else:
            timestamped_print("<save_trace_plot>: File not saved due to dialog error.")

    def toggle_onion_skins(self):
        self.onion_skins = self.onion_skins_switch.get()
        self.update_graph_lines()



def save_file_dialog(title="Save file", filetypes=(("All files", "*.*"),)):
    try:
        file_path = filedialog.asksaveasfilename(title=title, filetypes=filetypes)
        if file_path:
            return file_path
        else:
            return None
    except Exception as e:
        timestamped_print(f"<save_file_dialog>: Error getting filepath: {e}")
        return None

if __name__ == "__main__":

    READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
    WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

    init_timestamp(1, 0)

    pipes = PipeManager2.PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    def init_system(*args):
        config = filedialog.askopenfilename(title="select configuration file",
                                            filetypes=(("ini files", "*.ini"), ("All files", "*.*")))
        pipes.init_handel_task_command(config)
        time.sleep(1)
        pipes.start_system_task_command()

    def enable_pulser(*args):
        pipes.set_parameter_value_task(detChan=0, name="PULSERENA", value=1)

    def disable_pulser(*args):
        pipes.set_parameter_value_task(detChan=0, name="PULSERENA", value=0)

    app_width_default = 1200
    app_height_default = 800
    root = ctk.CTk()

    menu = MenuManager(root)
    menu.pack(side='top', anchor='nw')

    File = add_menu(menu.root, text="File")
    new = add_button(File, text="New ...")
    open_conf = add_button(File, text="Open Config ...", command=init_system)
    open_recent = add_menu(File, text="Open Recent")
    add_button(open_recent, text="Recent 1")
    add_button(open_recent, text="Recent 2")
    add_button(open_recent, text="Recent 3")
    add_button(open_recent, text="More ... ")
    save = add_button(File, text="Save")
    save_as = add_button(File, text="Save as ...")
    manage = add_menu(File, text="Manage")
    add_button(manage, text="Enable Pulser", command=enable_pulser)
    add_button(manage, text="Disable Pulser", command=disable_pulser)
    add_button(manage, text="Manage 3")
    add_button(manage, text="Manage 4")
    exit_b = add_button(File, text="Exit")

    Edit = add_menu(menu.root, text="Edit")
    undo = add_button(Edit, text="Undo")
    redo = add_button(Edit, text="redo")

    NestTest = add_menu(menu.root, text="Nest Test")
    nested_1 = add_menu(NestTest, text="Nested 1")
    nested_2 = add_menu(nested_1, text="Nested 2")
    nested_3 = add_menu(nested_2, text="Nested 3")
    nested_4 = add_menu(nested_2, text="Nested 4")
    nested_5 = add_menu(nested_2, text="Nested 5")

    navigate = add_menu(menu.root, text="Navigate")
    windows = add_menu(menu.root, text="Windows")
    about = add_menu(menu.root, text="about")

    menu.draw_menus()

    root.title("Trace Page Test")
    root.geometry(f'{app_width_default}x{app_height_default}')

    page = TracePage(root, pipes, num_detectors=1)  # <-Frame holds everything
    page.pack(side='top', fill='both', expand=True)  # place in main app differently

    root.mainloop()
