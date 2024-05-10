
import tkinter as tk
import customtkinter as ctk
from GraphWidgets import DynamicGraphWidget, LineInfo
import numpy as np


app_def_width = 800
app_def_height = 600

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Dynamic Graph Widget")
        self.geometry(f"{app_def_width}x{app_def_height}")

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        #set up plot 1
        self.frame_1 = ctk.CTkFrame(self, width=int(app_def_width/2), corner_radius=0)
        self.frame_1.grid(row=0, column=0, sticky='nsew')

        self.graph1 = DynamicGraphWidget(self.frame_1, annotate=True, custom_tools=True)
        self.graph1.pack(fill=tk.BOTH, expand=True)

        x_range = np.linspace(0, 6.28, 1000)
        Line1 = LineInfo(x_range, np.sin(20*x_range)*np.exp(-1*x_range), label='cursed')
        self.graph1.add_line(Line1)

        # set up plot 1
        self.frame_2 = ctk.CTkFrame(self, width=int(app_def_width / 2), corner_radius=0)
        self.frame_2.grid(row=0, column=1, sticky='nsew')

        self.graph2 = DynamicGraphWidget(self.frame_2, annotate=False)
        self.graph2.pack(fill=tk.BOTH, expand=True)

        x_range = np.linspace(0, 6.28, 1000)
        Line2 = LineInfo(x_range, np.sin(20 * x_range) * np.exp(x_range), label='asdag', color='red')
        self.graph2.add_line(Line2)

        self.frame_3 = ctk.CTkFrame(self, width=int(app_def_width / 2), corner_radius=0)
        self.frame_3.grid(row=1, column=0, sticky='nsew')

        self.graph3 = DynamicGraphWidget(self.frame_3, annotate=False)
        self.graph3.pack(fill=tk.BOTH, expand=True)

        x_range = np.linspace(0, 6.28, 1000)
        Line3 = LineInfo(x_range, np.sin(100 * x_range) * np.exp(x_range), label='3', color='green')
        self.graph3.add_line(Line3)

        self.frame_4 = ctk.CTkFrame(self, width=int(app_def_width / 2), corner_radius=0)
        self.frame_4.grid(row=1, column=1, sticky='nsew')

        self.graph4 = DynamicGraphWidget(self.frame_4, annotate=False, legend=True)
        self.graph4.pack(fill=tk.BOTH, expand=True)

        x_range = np.linspace(0, 6.28, 10000)
        Line4 = LineInfo(x_range, np.tan(4 * x_range), label='test line', color='red', linewidth=2)
        self.graph4.add_line(Line4)
        Line5 = LineInfo(x_range, np.tan(2 * x_range), label='test line 2', color='green', linewidth=1)
        self.graph4.add_line(Line5)


if __name__ == '__main__':
    app = App()
    app.mainloop()





