# Benjamin Waters | CSM SALER Research | 7/13/2024

import pandas as pd
import numpy as np
from components.GraphWidgets import DynamicGraphWidget
import pyarrow
from time import sleep
import sys
import os
import collections
import tkinter as tk
from tkinter.filedialog import askopenfilename, asksaveasfilename
import customtkinter as ctk
from components.ChannelFilter import ChannelFilterWidget
from components.SliderEntry import SliderEntryWidget
from utils.TimestampPrint import timestamped_print, init_timestamp

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme('themes/vampire.json')
mpl_theme = "themes/basic_dark.mplstyle"
init_timestamp(1, 0)


class FeatherViewer(ctk.CTkFrame):
    def __init__(self, root):
        super().__init__(root)
        self.root = root

        self.graph = None
        self.timestamp_label = None
        self.event_id_slider = None
        self.event_frame = None
        self.channel_selector = None
        self.file_label = None
        self.load_listmode_button = None
        self.load_feather_button = None
        self.load_frame = None
        self.root = root

        self.max_event_id = 100  # temp

        self.df = None
        self.times = []
        self.selected_channels = [0]
        self.selected_event = 0
        self.slider_debounce_id = None

        self.channel_colors = ["#FF0000",  # Bright Red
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
                               "#00F0FF",  # something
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
                               "#F0E68C"]  # Khaki

        self.create_widgets()


    def create_widgets(self):
        # Inner frame to use pack for widget arrangement
        self.load_frame = ctk.CTkFrame(self)
        self.load_frame.pack(anchor='nw', padx=5, pady=2)

        self.load_feather_button = ctk.CTkButton(self.load_frame, text="Load Feather", width=50, height=25,
                                                 command=self.load_feather)
        self.load_feather_button.pack(side='left', padx=5, pady=2)

        self.load_listmode_button = ctk.CTkButton(self.load_frame, text="Load Listmode Binary", width=50, height=25,
                                                  command=self.load_listmode_binary)
        self.load_listmode_button.pack(side='left', padx=2, pady=2)

        self.file_label = ctk.CTkLabel(self.load_frame, text='nothing loaded')
        self.file_label.pack(side='left', padx=2, pady=2)

        # Channel selector widget beneath the side-by-side widgets
        self.channel_selector = ChannelFilterWidget(self, num_detectors=1, hide_detector=True,
                                                    command=self.channel_selector_update)
        self.channel_selector.pack(side='top', anchor='nw', padx=5, pady=2)

        self.event_frame = ctk.CTkFrame(self)
        self.event_frame.pack(anchor='nw', padx=5, pady=2)

        self.event_id_slider = SliderEntryWidget(self.event_frame, label_text="event_id", label_anchor='w',
                                                 slider_from=0,
                                                 slider_to=self.max_event_id,
                                                 slider_default=0,
                                                 slider_step_size=1,
                                                 command=self.on_slider_slide,
                                                 release_command=self.on_slider_release,
                                                 slider_width=400)
        self.event_id_slider.pack(side='left', anchor='nw', padx=2, pady=2)

        self.timestamp_label = ctk.CTkLabel(self.event_frame, text="Time: ")
        self.timestamp_label.pack(side='left', anchor='nw', padx=2, pady=2)

        self.graph = DynamicGraphWidget(self, theme_path=mpl_theme, figsize=(14, 6),
                                        title="Trace",
                                        x_label="Samples",
                                        y_label="ADC Counts")
        self.graph.pack(side='top', anchor='nw', padx=5, pady=2)
        self.graph.figure.tight_layout()

    # creates a feather file
    def load_listmode_binary(self):
        filepath = askopenfilename(title="Select a File", filetypes=(("Binary files", "*.bin"), ("all files", "*.*")))
        savepath = asksaveasfilename(title="Select a File", filetypes=(("Feather", "*.feather"), ("all files", "*.*")))

        if not filepath:
            return

        if savepath:
            if not savepath.endswith(".feather"):
                savepath += ".feather"
            print(f"Saving feather to: {savepath}")
        else:
            return

        try:
            listmode_11_bin_to_feather(filepath, savepath)
            self.load_feather(internal_filepath=savepath)
        except Exception as e:
            print(f"Something went wrong loading the selected file: error {e}")

        self.update_plot()

    # loads a feather file
    def load_feather(self, internal_filepath=None):
        if internal_filepath is None:
            filepath = askopenfilename(title="Select a Feather File", filetypes=(("Feather Files", "*.feather"),
                                                                                 ("CSV files", "*.csv"),
                                                                                 ("Text files", "*.txt*"),
                                                                                 ("all files", "*.*")))
        else:
            filepath = internal_filepath

        if not filepath:
            return  # If no file was selected, just return

        try:
            # Check the size of the file
            file_size = os.path.getsize(filepath)
            size_limit = 2 * 1024 * 1024 * 1024  # 2 GB in bytes

            if file_size > size_limit:
                timestamped_print(f"File {filepath} is larger than 2 GB and will not be loaded.")
                # todo make a chunk handler instead of just closing
                return

            self.df = pd.read_feather(filepath)
        except Exception as e:
            timestamped_print(f"Error reading feather file: {filepath}\n error: {e}")
            return

        if self.df is not None:
            self.file_label.configure(text=filepath)
            self.max_event_id = self.df['eventID'].max()
            self.event_id_slider.configure_slider(to=self.max_event_id, number_of_steps=self.max_event_id)
            self.event_id_slider.update_entry(0)
            self.times = self.df['time'].unique().tolist()

        self.update_plot()

    def channel_selector_update(self, *args):
        self.selected_channels = self.channel_selector.get_index_list()
        self.update_plot()
        print(self.selected_channels)

    def on_slider_slide(self, *args):

        if self.df is not None:
            self.selected_event = args[0]
            result = self.df[
                (self.df['eventID'] == self.selected_event) & (self.df['channel'] == self.selected_channels[0])]
            time = result.iloc[0]['time']
            self.timestamp_label.configure(text=f"Time: {time}")

            # debounce to avoid recursion depth limit from redrawing
            if self.slider_debounce_id is not None:
                self.root.after_cancel(self.slider_debounce_id)
            if len(self.selected_channels) == 1:
                self.slider_debounce_id = self.root.after(10, self.update_plot)

    def update_plot(self):
        if self.df is not None:
            result = self.df[
                (self.df['eventID'] == self.selected_event) & (self.df['channel'].isin(self.selected_channels))]
            self.graph.clear_lines()
            for index, row in result.iterrows():
                self.graph.add_line(np.arange(0, len(row['trace'])), row['trace'], linewidth=0.5,
                                    color=self.channel_colors[row['channel']],
                                    label=f"Channel {row['channel']}")
            if self.selected_channels.__len__() > 1:
                self.graph.ax.legend(prop={'size': 6}, loc='upper right')
            else:
                legend = self.graph.ax.get_legend()
                if legend is not None:
                    legend.remove()

            self.graph.plot_update()
            self.graph.canvas.draw_idle()

    def on_slider_release(self, *args):
        self.update_plot()


# written by Andrew Marino, heavily gutted by me
# thanks again though Drew
def listmode_11_bin_to_feather(inFile, outFile):
    TRACELEN = 0
    headerSpacing = 0

    # TRACELEN and header spacing are in the file header, so I suppose I should get them (yes you should drew)
    # TRACELEN is word 20, header spacing is word 8
    # WORDS ARE 2 BYTES
    with open(inFile, "rb") as tempF:
        tempF.seek(20 * 2, 0)  # 20 words from beginning of file
        TRACELEN = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
        tempF.seek(8 * 2, 0)  # 8 words from beginning of file
        headerSpacing = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
    print("TRACELEN:", TRACELEN, "HEADER SPACING:", headerSpacing)

    dtype = np.dtype([
        ("channel", np.ushort),
        ("eventID", np.ushort, 2),
        ("time", np.ushort, 4),
        ("trace", np.ushort, TRACELEN),
        ("EEEE", np.ushort)
    ])
    dtype2 = np.dtype([
        ("channel", np.ushort),
        ("eventID", np.ushort, 2),
        ("time", np.ushort, 4),
        ("trace", np.ushort, TRACELEN)
    ])

    f = open(inFile, "rb")

    if not os.path.isfile(inFile):
        print(f"Input file '{inFile}' does not exist!")
        sys.exit(1)

    if os.path.isfile(outFile):
        print(f"Output file '{outFile}' exists!")
        sys.exit(2)

    full_data = collections.deque()
    exit_flag = False
    while True:
        temp = 0
        while temp != b'\xee\xee':
            temp = f.read(2)
            if temp == b'':
                exit_flag = True
                break
        if exit_flag:
            break
        full_data.append(np.fromfile(f, dtype=dtype, count=headerSpacing)[['channel', 'eventID', 'time', 'trace']])

    data = np.empty(headerSpacing * (len(full_data) - 1) + len(full_data[-1]), dtype=dtype2)
    i = 0
    while full_data:
        data[headerSpacing * i:headerSpacing * i + len(full_data[0])] = full_data[0]
        i += 1
        full_data.popleft()

    df = pd.DataFrame()

    # pyarrow doesn't support byte-swapped arrays, and pandas doesn't support casting 2D arrays to columns.
    # Otherwise I'd do this all at once but instead everything needs a custom management :(

    # Channel is easy, no change
    df['channel'] = data['channel']

    # Event ID is 2 ushorts with the second ushort the most significant word and the first the least.
    df['eventID'] = np.left_shift(data['eventID'][:, 1], 16, dtype=np.uint32) + data['eventID'][:, 0]

    # Time is similar but is in ushorts ABCD and should be DCBA
    # Also, it's in units of 20 ns since run start, so the last step converts it to seconds
    df['time'] = (
            np.left_shift(data['time'][:, 3], 16 * 3, dtype=np.uint64)
            + np.left_shift(data['time'][:, 2], 16 * 2, dtype=np.uint64)
            + np.left_shift(data['time'][:, 1], 16 * 1, dtype=np.uint32)
            + data['time'][:, 0]
    )
    df['time'] = np.multiply(df['time'], 2e-8, casting='safe')

    # Trace is TRACELEN (8192, I hope) ushorts, no weirdness here EXCEPT that pandas doesn't take 2D arrays, convert to series
    df['trace'] = pd.Series(data['trace'].tolist())

    df.to_feather(outFile)


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry('1200x600')
    root.title('Listmode 11 Output Viewer')

    page = FeatherViewer(root)
    page.pack(side='top', fill='both', expand=True)

    root.mainloop()
