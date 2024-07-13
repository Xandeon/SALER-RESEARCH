

import pandas as pd
import numpy as np
from GraphWidgets import DynamicGraphWidget
import tkinter as tk
import matplotlib.pyplot as plt
import customtkinter as ctk


class FeatherViewer(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent


        # widgets
        self.load_button = ctk.CTkButton



    def load_feather(self, filepath):
        pass


if __name__ == "__main__":


    root = tk.Tk()
    root.geometry('500x500')

    page = FeatherViewer(root)
    page.pack(side='top', fill='both', expand=True)

    root.mainloop()


