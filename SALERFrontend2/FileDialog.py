
import tkinter as tk
import customtkinter as ctk
from customtkinter import CTkFrame, CTkButton, CTkLabel
from tkinter import filedialog, Frame, Button, Label

class FileDialog(CTkFrame):
    def __init__(self, parent=None, filetypes=(("All files", "*.*"),), **kwargs):
        super().__init__(parent, **kwargs)
        self.parent = parent
        self.filetypes = filetypes

        self.label = CTkLabel(self, text="Configuration File:")
        self.label.pack(side=tk.LEFT, padx=2)

        self.select_button = CTkButton(self, text="Select", width=30, height=25, command=self.open_file_dialog)
        self.select_button.pack(side=tk.LEFT, padx=2)

        self.selected_path_label = CTkLabel(self, text="")
        self.selected_path_label.pack(side=tk.LEFT, padx=2)

    def open_file_dialog(self):
        file_path = filedialog.askopenfilename(title="Select a file", filetypes=self.filetypes)
        if file_path:
            self.selected_path_label.configure(text=f"{file_path}")
            print(f"Selected file path: {file_path}")
        else:
            self.selected_path_label.configure(text="No file selected.")
            print("No file selected.")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("File Dialog Demo")
    root.geometry("800x40")

    ctk.set_appearance_mode('dark')
    ctk.set_default_color_theme('themes/shego.json')

    file_dialog_frame = FileDialog(root, filetypes=(("INI files", "*.ini"), ("All files", "*.*")))
    file_dialog_frame.pack(fill="both", expand=True)

    root.mainloop()