# Benjamin Waters | CSM SALER Research | 6/22/2024
# Idea is to be able to fuck with this channels settings in a set environment. See how where the bias and zero are
# placed effect the trace output


import tkinter as tk
import customtkinter as ctk
from GraphWidgets import DynamicGraphWidget
from ChannelFilter import ChannelFilterWidget


class ChannelInsightPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent

        # grid setup -----------------
        self.grid_rowconfigure(0, weight=0, minsize=50)
        self.grid_rowconfigure(1, weight=0, minsize=400)
        self.grid_rowconfigure(2, weight=0, minsize=300)

        self.grid_columnconfigure(0, weight=3, minsize=220)
        self.grid_columnconfigure(1, weight=2, minsize=400)
        self.grid_columnconfigure(2, weight=1, minsize=600)

        self.load_widgets()

    def load_widgets(self):

        # label
        self.label_frame = ctk.CTkFrame(self, fg_color="green")
        self.label_frame.grid(row=0, column=0, sticky='nsew')

        self.label = ctk.CTkLabel(self.label_frame, text="Label Text", font=ctk.CTkFont("Roboto", size=20))
        self.label.grid(row=0, column=0, sticky='w')

        # side bar

        self.side_bar_frame = ctk.CTkFrame(self, fg_color="blue")
        self.side_bar_frame.grid(row=1, column=0, rowspan=2, sticky='nsew')


        # channel selector
        self.channel_selector = ChannelFilterWidget(self, 1)
        self.channel_selector.grid(row=0, column=1, sticky='w')

        # bias plot
        self.bias_graph = DynamicGraphWidget(self, figsize=(4, 6),
                                             title="Bias Scan Plot",
                                             x_label="Voltage (uV)",
                                             y_label="Current (someAmps)",
                                             origin_lines=True)
        self.bias_graph.grid(row=1, column=1, padx=5, pady=5, sticky='nsew')

        # bias options
        self.bias_options_frame = ctk.CTkFrame(self, fg_color="red")
        self.bias_options_frame.grid(row=2, column=1, sticky='nsew')








    def destroy_widgets(self):
        pass

    def load_channel(self, detChan: int):
        pass








if __name__  == "__main__":
    app_width_default = 1400
    app_height_default = 800

    root = ctk.CTk()

    root.title("Channel Insight Page Test")
    root.geometry(f'{app_width_default}x{app_height_default}')

    page = ChannelInsightPage(root)
    page.pack(side='top', fill='both', expand=True)

    root.mainloop()
