
# Benjamin Waters | CSM SALER Research | I have no idea when I made this May 2024

import tkinter as tk
import customtkinter as ctk

class ChannelFilterWidget(ctk.CTkFrame):
    def __init__(self,
                 parent,
                 num_detectors,
                 command=None,
                 hide_detector=False
                 ):
        super().__init__(parent)
        self.parent = parent
        self.command = command
        self.hide_detector = hide_detector
        # Vars

        self.num_detectors = num_detectors
        self.detector_drop_values = ['X'] if self.hide_detector else initialize_string_list(self.num_detectors)
        self.detector_setting = 'X' if self.hide_detector else 'All'

        self.bank_setting = 'All'

        self.selected_channel = 0
        self.selected_channel_text = tk.StringVar()
        self.selected_channel_text.set(f'{self.selected_channel}')

        self.num_channels = self.num_detectors * 32

        self.all_channel_list = initialize_string_list(self.num_channels)
        self.valid_channel_list = self.all_channel_list
        self.change_channels = False
        self.change_select = False
        self.entry_box_current_index = 0
        self.entry_box_max_index = self.num_channels

        # Layout

        self.channel_filter_label = ctk.CTkLabel(self, text='Channel Select', font=ctk.CTkFont(size=12))
        self.channel_filter_label.grid(row=0, column=0, padx=5, pady=2, sticky='w')

        self.channel_filter_icon_label = ctk.CTkLabel(self, text='\U0001F50E', font=ctk.CTkFont('Helvetica', size=18))
        self.channel_filter_icon_label.grid(row=0, column=1, padx=2, pady=2, sticky='w')
        # detectors
        self.detector_label = ctk.CTkLabel(self, text='Detector:')
        self.detector_label.grid(row=0, column=2, padx=2, pady=2, sticky='w')

        self.detector_dropdown = ctk.CTkOptionMenu(self, values=self.detector_drop_values, width=40, height=25,
                                                   command=self.update_detector_setting)
        self.detector_dropdown.grid(row=0, column=3, padx=2, pady=2, sticky='w')
        if self.hide_detector:
            self.detector_dropdown.configure(state='disabled')

        # banks
        self.bank_label = ctk.CTkLabel(self, text='Bank:')
        self.bank_label.grid(row=0, column=4, padx=2, pady=2, sticky='w')

        self.bank_dropdown = ctk.CTkOptionMenu(self, values=['All', '0', '1', '2', '3'], width=40, height=25,
                                               command=self.update_bank_setting)
        self.bank_dropdown.grid(row=0, column=5, padx=2, pady=2, sticky='w')

        # channels

        self.channel_label = ctk.CTkLabel(self, text='Channel:')
        self.channel_label.grid(row=0, column=6, padx=2, pady=2, sticky='w')

        self.decrease_button = ctk.CTkButton(self, text='<', width=25, height=25, command=self.decrease_channel)
        self.decrease_button.grid(row=0, column=7, padx=2, pady=2, sticky='w')

        self.channel_entry_box = ctk.CTkEntry(self, textvariable=self.selected_channel_text, width=40, height=25)
        self.channel_entry_box.grid(row=0, column=8, padx=2, pady=2, sticky='w')
        self.channel_entry_box.bind("<Return>", command=self.update_entry_on_return)
        self.channel_entry_box.bind("<FocusOut>", command=self.update_entry_on_return)

        self.increase_button = ctk.CTkButton(self, text='>', width=25, height=25, command=self.increase_channel)
        self.increase_button.grid(row=0, column=9, padx=2, pady=2,  sticky='w')

        self.all_switch = ctk.CTkSwitch(self, text='All in Range', onvalue=True, offvalue=False,
                                        command=self.update_channel_entry_text)
        self.all_switch.grid(row=0, column=10, padx=2, pady=2, sticky='w')

        self.generate_valid_channels_list() # init the list

    def get_index_list(self):
        if self.all_switch.get():
            return [int(index) for index in self.valid_channel_list]
        else:
            return [int(self.valid_channel_list[self.entry_box_current_index]), ]

    def update_entry_on_return(self, *args):
        self.focus()
        temp_value = self.selected_channel

        try:
            temp_value = int(self.selected_channel_text.get())
        except Exception as e:
            print(f"{e}")
            self.selected_channel_text.set(f"{self.selected_channel}")
            return

        if temp_value == self.selected_channel:
            return

        if temp_value <= 0:
            temp_value = 0
        elif temp_value >= self.entry_box_max_index:
            temp_value = self.entry_box_max_index - 1

        self.selected_channel = temp_value
        self.selected_channel_text.set(f"{self.valid_channel_list[temp_value]}")
        self.entry_box_current_index = temp_value
        self.all_switch.deselect()
        self.update_channel_entry_text()


    def update_detector_setting(self, value: str):
        self.detector_setting = value
        # recalculate channels
        self.generate_valid_channels_list()
        self.update_channel_entry_limit()

    def update_bank_setting(self, value: str):
        self.bank_setting = value
        self.generate_valid_channels_list()
        self.update_channel_entry_limit()

    def update_channel_entry_limit(self):
        if not self.valid_channel_list.__contains__(self.selected_channel_text.get()):
            self.entry_box_current_index = 0
        self.entry_box_max_index = len(self.valid_channel_list)-1
        self.update_channel_entry_text()

    def update_channel_entry_text(self):
        if self.all_switch.get():
            self.selected_channel_text.set('All')
        else:
            self.selected_channel_text.set(self.valid_channel_list[self.entry_box_current_index])

        if self.command is not None:
            self.command(self.change_channels, self.change_select)
            self.change_channels = False
            self.change_select = False

    def increase_channel(self):
        temp_index = self.entry_box_current_index + 1
        if temp_index < self.entry_box_max_index:
            self.entry_box_current_index = temp_index
        self.all_switch.deselect()
        self.change_select = True
        self.update_channel_entry_text()
        self.generate_valid_channels_list()

    def decrease_channel(self):
        temp_index = self.entry_box_current_index - 1
        if temp_index >= 0:
            self.entry_box_current_index = temp_index
        self.all_switch.deselect()
        self.change_select = True
        self.update_channel_entry_text()
        self.generate_valid_channels_list()

    def generate_valid_channels_list(self):

        index_min = 0
        index_max = self.num_channels

        if self.detector_setting != 'All':
            try:
                det_set = int(self.detector_setting)
                index_min = det_set * 32
                index_max = ((det_set + 1) * 32)
            except Exception as e:
                print(f'{e}')

        temp_list = self.all_channel_list[index_min:index_max]

        final_list = temp_list
        if self.bank_setting != 'All':
            try:
                bank = int(self.bank_setting)

                bank_size = 8
                total_size = len(temp_list)
                final_list = []

                for i in range(0, total_size, 32):
                    start_index = i + bank * bank_size
                    end_index = start_index + bank_size
                    final_list.extend(temp_list[start_index:end_index])
            except Exception as e:
                print(f'{e}')

        self.change_channels = True
        self.valid_channel_list = final_list

    def disable_chans(self, chan):
        pass


def initialize_string_list(N, prepend=None):
    string_list = [str(i) for i in range(N)]
    if prepend is not None:
        string_list.insert(0, prepend)
    return string_list


if __name__ == '__main__':
    root = ctk.CTk()  # Initialize the custom Tkinter window
    root.geometry("600x50")  # Set the window size

    # Create an instance of the ChannelFilterWidget with an example number of detectors
    widget = ChannelFilterWidget(root, num_detectors=4)
    widget.pack(fill='both', expand=True)

    root.mainloop()

