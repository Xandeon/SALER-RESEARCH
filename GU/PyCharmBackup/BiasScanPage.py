# Benjamin Waters | CSM SALER Research

import customtkinter as ctk
import tkinter as tk
from GraphWidgets import DynamicGraphWidget
from ButtonPlot import ButtonPlotWidget
from LabelEntryLabel import LabelEntryLabelWidget
from ChannelFilter import ChannelFilterWidget
from SliderEntry import SliderEntryWidget

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class BiasScanPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent


        # data vars
        self._zero = 0
        self._bias = 0.5
        self.data_domain = (-4, 4)


        # variables
        self.num_detectors = 4
        self.button_plots = []
        self.plot_columns = 8
        self.plot_figsize = (0.5, 0.5)

        self.bias_color = '#0077BE'
        self.bias_hover_color = '#00507B'
        self.zero_color = '#8A9A5B'
        self.zero_hover_color = '#68713D'

        # main grid config
        self.grid_rowconfigure(0, weight=0, minsize=50)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self.grid_columnconfigure(0, weight=1, minsize=200)
        self.grid_columnconfigure(1, weight=2, minsize=400)
        self.grid_columnconfigure(2, weight=1, minsize=600)

        # ------------------------------------------ Side Bar Settings ----------------------------------------------

        self.bias_scan_side_bar = ctk.CTkFrame(self, fg_color='magenta')
        self.bias_scan_side_bar.grid(row=0, column=0, rowspan=4, sticky='nsew')

        self.bias_settings_label = ctk.CTkLabel(self.bias_scan_side_bar, text='Bias Scan Settings', font=ctk.CTkFont(size=12))
        self.bias_settings_label.grid(row=0, column=0, padx=5, pady=2, sticky='w')

        self.start_offset_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Start Offset", "V",
                                                      def_value=-5, min_value=-5, max_value=5, step_size=0.004,
                                                      fg_color='green', global_padding=2)
        self.start_offset_lel.grid(row=1, column=0, sticky='nsew')

        self.scan_steps_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Scan Steps", "",
                                                      def_value=100, min_value=10, max_value=1000, step_size=1,
                                                      fg_color='orange', global_padding=2)
        self.scan_steps_lel.grid(row=2, column=0, sticky='nsew')

        self.step_size_lel = LabelEntryLabelWidget(self.bias_scan_side_bar, "Step Size", "V",
                                                      def_value=0.004, min_value=0.004, max_value=1, step_size=0.004,
                                                      fg_color='pink', global_padding=2)
        self.step_size_lel.grid(row=3, column=0, sticky='nsew')

        # ------------------------------------------- Bias Actions --------------------------------------------------

        self.bias_actions_frame = ctk.CTkFrame(self, fg_color='red')
        self.bias_actions_frame.grid(row=0, column=1, columnspan=2, sticky='nsew')

        self.scan_button = ctk.CTkButton(self.bias_actions_frame, text='Scan', height=25)
        self.scan_button.grid(row=0, column=0, padx=2, pady=2, sticky='w')

        self.save_data_button = ctk.CTkButton(self.bias_actions_frame, text='Save Data', height=25)
        self.save_data_button.grid(row=0, column=1, padx=2, pady=2, sticky='w')

        self.save_image_button = ctk.CTkButton(self.bias_actions_frame, text='Save Plot (png)', height=25)
        self.save_image_button.grid(row=0, column=2, padx=2, pady=2, sticky='w')

        # ------------------------------------------- Dynamic Plot --------------------------------------------------

        self.dyn_graph = DynamicGraphWidget(self, figsize=(6, 5), grid_value=True, annotate=True,
                                            title='Bias Scan', x_label='Voltage', y_label='Current', origin_lines=True)
        self.dyn_graph.grid(row=1, column=1, sticky='nsew')
        self.dyn_graph.set_x_range(self.data_domain)
        self.zero_line = self.dyn_graph.ax.axvline(0.0, color=self.zero_color, linewidth=2, alpha=0.7)
        self.bias_line = self.dyn_graph.ax.axvline(1, color=self.bias_color, linewidth=2, alpha=0.7)

        # ------------------------------------------- Channel and Plot options -------------------------------------

        self.channel_options = ctk.CTkFrame(self, fg_color='blue')
        self.channel_options.grid(row=2, column=1, sticky='nsew')

        self.zero_slider = SliderEntryWidget(self.channel_options, label_text='Zero',
                                             slider_from=self.data_domain[0],
                                             slider_to=self.data_domain[1],
                                             slider_step_size=0.04, entry_width=60,
                                             command=self.update_zero)
        self.zero_slider.set(self._zero)
        self.zero_slider.configure_slider(button_color=self.zero_color, button_hover_color=self.zero_hover_color)
        self.zero_slider.grid(row=0, column=0, padx=2, pady=2, sticky='nsew')

        self.bias_slider = SliderEntryWidget(self.channel_options, label_text='Bias',
                                             slider_from=self.data_domain[0],
                                             slider_to=self.data_domain[1],
                                             slider_step_size=0.04, entry_width=60,
                                             command=self.update_bias)
        self.bias_slider.set(self._bias)
        self.bias_slider.configure_slider(button_color=self.bias_color, button_hover_color=self.bias_hover_color)
        self.bias_slider.grid(row=0, column=2, padx=2, pady=2, sticky='nsew')


        # ------------------------------------------- Channel Selector System ---------------------------------------

        self.channel_selector_frame = ctk.CTkFrame(self, fg_color='violet')
        self.channel_selector_frame.grid(row=1, column=2, rowspan=3, sticky='nsew')

        self.channel_selector = ChannelFilterWidget(self.channel_selector_frame, num_detectors=self.num_detectors,
                                                    command=self.channel_selector_command)
        self.channel_selector.grid(row=0, column=0, padx=2, pady=2, sticky='ew')

        self.scroll_frame = ctk.CTkScrollableFrame(self.channel_selector_frame, fg_color='white', height=680)
        self.scroll_frame.grid(row=1, column=0, rowspan=5, padx=2, pady=2, sticky='nsew')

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
                count += 1

        self.button_plots[0].select()

    def update_bias(self, *args):
        self._bias = args[0]
        self.update_bias_line()

    def update_zero(self, *args):
        self._zero = args[0]
        self.update_zero_line()

    def update_bias_line(self):
        self.bias_line.set_xdata([self._bias, self._bias])
        self.dyn_graph.canvas.draw_idle()

    def update_zero_line(self):
        self.zero_line.set_xdata([self._zero, self._zero])
        self.dyn_graph.canvas.draw_idle()

    def update_channel_selection_click(self, *args):
        id = args[0]
        for button in self.button_plots:
            if button.get_id() != id:
                button.deselect()

    def channel_selector_command(self, *args):
        print(self.channel_selector.valid_channel_list)
        print(self.channel_selector.selected_channel_text.get())
        print(args[0])
        print(args[1])

        if args[0]:
            self.refresh_button_plots()


if __name__ == "__main__":
    app_width_default = 1400
    app_height_default = 800

    root = ctk.CTk()

    root.title("Trace Page Test")
    root.geometry(f'{app_width_default}x{app_height_default}')

    page = BiasScanPage(root)  # <-Frame holds everything
    page.pack(side='top', fill='y', expand=True)    # place in main app differently

    root.mainloop()


