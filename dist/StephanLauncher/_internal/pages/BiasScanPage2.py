# Benjamin Waters | CSM SALER Research

import customtkinter as ctk
import tkinter as tk
from components.ButtonPlot import ButtonPlotWidget
from components.LabelEntryLabel import LabelEntryLabelWidget
from components.ChannelFilter import ChannelFilterWidget
from components.SliderEntry import SliderEntryWidget
from components.GraphWidgets2 import GraphFrame, CustomInfiniteLine
import pyqtgraph as pg

import numpy as np
# todo add scale bar for small plots
#

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


def generate_random_plot(domain):
    # Randomly choose some coefficients for a polynomial
    poly_coeffs = np.random.uniform(-1, 1, size=3)

    # Create a smooth curve using a polynomial
    polynomial_part = poly_coeffs[0] * domain ** 2 + poly_coeffs[1] * domain + poly_coeffs[2]

    # Add a sine wave component with a random amplitude and frequency
    sine_amplitude = np.random.uniform(0.5, 1.5)
    sine_frequency = np.random.uniform(0.5, 2.0)
    sine_wave_part = sine_amplitude * np.sin(sine_frequency * domain)

    # Add some randomness but keep it smooth using a low-frequency sine wave
    random_amplitude = np.random.uniform(0.1, 0.5)
    random_frequency = np.random.uniform(0.05, 0.2)
    random_wave_part = random_amplitude * np.sin(random_frequency * domain * np.random.uniform(1.0, 10.0))

    # Combine all parts to create the final plot values
    values = polynomial_part + sine_wave_part + random_wave_part

    return values

class BiasScanPage(ctk.CTkFrame):

    def fake_scan(self):
        start = self.start_offset_lel.get_numeric_var()
        stop = -1 * self.start_offset_lel.get_numeric_var()
        step_size = self.step_size_lel.get_numeric_var()
        self.domain = np.arange(start, stop, step_size)
        print(f"doing fake scan on domain: {self.domain} {start} {stop} {step_size}")

        # simulates doing the scan
        self.scans = []
        for i in range(self.num_detectors*32):
            self.scans.append(generate_random_plot(self.domain))

        print("Updating plots")
        for plot in self.button_plots:
            plot.clear_lines()

            plot.add_line(self.domain, self.scans[plot.get_id()])
            plot.canvas.draw_idle()

    def __init__(self, parent, num_detectors=1):
        super().__init__(parent)
        self.parent = parent

        # data vars
        self._zero = 0
        self._bias = 0.5
        self.data_domain = (-4, 4)

        self.scans = []
        self.noise = []
        self.domain = []

        # variables
        self.num_detectors = num_detectors
        self.button_plots = []
        self.valid_channels = []
        self.plot_columns = 4
        self.plot_figsize = (0.95, 0.95)

        self.bias_color = '#0077BE'
        self.bias_hover_color = '#00507B'
        self.zero_color = '#8A9A5B'
        self.zero_hover_color = '#68713D'

        # ------------------------------------------ Side Bar Settings ----------------------------------------------

        self.bias_scan_side_bar = ctk.CTkScrollableFrame(self, width=200)
        self.bias_scan_side_bar.pack(side='left', fill='y')

        self.bias_settings_label = ctk.CTkLabel(self.bias_scan_side_bar, text='Bias Scan Settings:',
                                                font=ctk.CTkFont(size=12))
        self.bias_settings_label.pack(side='top', anchor='nw')

        self.start_offset_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Start Offset", "V",
                                                      def_value=-5, min_value=-5, max_value=5, step_size=0.004,
                                                      global_padding=2)
        self.start_offset_lel.pack(side='top', anchor='nw')

        self.scan_steps_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Scan Steps", "",
                                                    def_value=100, min_value=10, max_value=1000, step_size=1,
                                                    global_padding=2)
        self.scan_steps_lel.pack(side='top', anchor='nw')

        self.step_size_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Step Size", "V",
                                                   def_value=0.04, min_value=0.004, max_value=1, step_size=0.004,
                                                   global_padding=2)
        self.step_size_lel.pack(side='top', anchor='nw')

        self.bias_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Bias", "V", def_value=0.5, max_value=4,
                                              min_value=-4, step_size=0.004, global_padding=2,
                                              command=self.update_bias_from_lel)
        self.bias_lel.pack(side='top', anchor='nw')

        self.zero_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Zero", "V", def_value=0.5, max_value=4,
                                              min_value=-4, step_size=0.004, global_padding=2,
                                              command=self.update_zero_from_lel)
        self.zero_lel.pack(side='top', anchor='nw')

        # ------------------------------------------- Bias Actions --------------------------------------------------

        self.middle_column_frame = ctk.CTkFrame(self)
        self.middle_column_frame.pack_propagate(False)
        self.middle_column_frame.pack(side='left', expand=True, fill='both')

        self.bias_actions_frame = ctk.CTkFrame(self.middle_column_frame)
        self.bias_actions_frame.pack(side='top')

        self.scan_button = ctk.CTkButton(self.bias_actions_frame, text='Scan', height=25, command=self.fake_scan)
        self.scan_button.pack(side='left')

        self.save_data_button = ctk.CTkButton(self.bias_actions_frame, text='Save Data', height=25)
        self.save_data_button.pack(side='left')

        self.save_image_button = ctk.CTkButton(self.bias_actions_frame, text='Save Plot (png)', height=25)
        self.save_image_button.pack(side='left')

        # ------------------------------------------- Dynamic Plot --------------------------------------------------

        self.graph = GraphFrame(self.middle_column_frame, width=700, height=700)
        self.graph.pack(side='top', expand=True, fill='both')

        self.zero_line = CustomInfiniteLine(drag_command=self.update_zero_from_dragline,
                                            drag_finish_command=None,
                                            angle=90,
                                            movable=True,
                                            pen=pg.mkPen(color='blue', width=2),
                                            hoverPen=pg.mkPen(color='cyan', width=2),
                                            bounds=[-4, 4],
                                            span=(-2000, 2000))
        self.graph.add_item(self.zero_line)
        self.zero_line.setPos(-1)

        self.bias_line = CustomInfiniteLine(drag_command=self.update_bias_from_dragline,
                                            drag_finish_command=None,
                                            angle=90,
                                            movable=True,
                                            pen=pg.mkPen(color='red', width=2),
                                            hoverPen=pg.mkPen(color='orange', width=2),
                                            bounds=[-4, 4],
                                            span=(-2000, 2000))
        self.graph.add_item(self.bias_line)
        self.bias_line.setPos(1)
        self.graph.set_x_range(-4, 4)

        # self.dyn_graph.grid(row=1, column=1, sticky='nsew')
        # self.dyn_graph.set_x_range(self.data_domain)
        # self.zero_line = self.dyn_graph.ax.axvline(0.0, color=self.zero_color, linewidth=2, alpha=0.7)
        # self.bias_line = self.dyn_graph.ax.axvline(1, color=self.bias_color, linewidth=2, alpha=0.7)

        # ------------------------------------------- Channel and Plot options -------------------------------------


        # ------------------------------------------- Channel Selector System ---------------------------------------

        self.channel_selector_frame = ctk.CTkFrame(self, width=650)
        self.channel_selector_frame.pack(side='left', fill='both')

        self.channel_selector = ChannelFilterWidget(self.channel_selector_frame, num_detectors=self.num_detectors,
                                                    command=self.channel_selector_command)
        self.channel_selector.pack(side='top')
        self.channel_selector.all_switch.grid_forget()
        self.valid_channels = self.channel_selector.valid_channel_list

        self.scroll_frame = ctk.CTkScrollableFrame(self.channel_selector_frame, height=680)
        self.scroll_frame.pack(side='top', expand=True, fill='both')

        self.refresh_button_plots()

    def refresh_button_plots(self):
        num_plots = len(self.channel_selector.valid_channel_list)

        for button in self.button_plots:
            button.destroy()

        self.button_plots = []

        count = 0
        for i in range(int(num_plots / self.plot_columns)):
            for j in range(self.plot_columns):
                print(f'{i} , {j}')
                # todo get init lines from total line array
                button_plot = ButtonPlotWidget(self.scroll_frame,
                                               figsize=self.plot_figsize,
                                               title=self.channel_selector.valid_channel_list[count],
                                               title_size=9,
                                               command=self.update_channel_selection_click)
                button_plot.grid(row=i, column=j, padx=2, pady=1, sticky='nw')
                self.button_plots.append(button_plot)

                if len(self.scans) > 0:
                    button_plot.add_line(self.domain, self.scans[int(self.channel_selector.valid_channel_list[count])])
                    button_plot.canvas.draw_idle()

                count += 1

        self.button_plots[0].select()

    # todo make all of thes do the send command/ response loop to ensure value actually sticks in backend
    def update_bias_from_dragline(self, *args):
        val = args[0]
        self.bias_lel.set_numeric_var(val)

    def update_bias_from_lel(self, *args):
        val = self.bias_lel.get_numeric_var()
        self.bias_line.setPos(val)

    def update_zero_from_dragline(self, *args):
        val = args[0]
        self.zero_lel.set_numeric_var(val)

    def update_zero_from_lel(self, *args):
        val = self.zero_lel.get_numeric_var()
        self.zero_line.setPos(val)

    def update_channel_selection_click(self, *args):
        id = args[0]  # button that was clicked
        for button in self.button_plots:
            if button.get_id() != id:
                button.deselect()

        self.channel_selector.selected_channel = id
        self.channel_selector.entry_box_current_index = id
        self.channel_selector.selected_channel_text.set(f"{id}")

        if len(self.scans) > 0:
            self.graph.clear_lines()
            self.graph.add_line(self.domain, self.scans[id])

    def channel_selector_command(self, *args):

        if self.channel_selector.valid_channel_list != self.valid_channels:
            self.valid_channels = self.channel_selector.valid_channel_list
            self.refresh_button_plots()

        if args[0]:
            selected = self.channel_selector.selected_channel_text.get()  # string type
            print(f"selected: {selected}")
            print(self.valid_channels)

            if selected in self.valid_channels:

                if self.button_plots:
                    for plot in self.button_plots:
                        plot.deselect()

                    self.button_plots[int(selected)].select()

                    if len(self.scans) > 0:
                        self.graph.clear_lines()
                        self.graph.add_line(self.domain, self.scans[int(selected)])


if __name__ == "__main__":
    app_width_default = 1400
    app_height_default = 800

    root = ctk.CTk()

    root.title("Bias Scan Page Test")
    root.geometry(f'{app_width_default}x{app_height_default}')

    page = BiasScanPage(root)  # <-Frame holds everything
    page.pack(side='top', fill='both', expand=True)  # place in main app differently

    root.mainloop()
