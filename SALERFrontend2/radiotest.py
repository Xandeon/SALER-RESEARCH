

import customtkinter as ctk

ctk.set_appearance_mode("dark")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.button1 = ctk.CTkButton(self, text="on", command=self.on_button)
        self.button1.pack()

        self.button2 = ctk.CTkButton(self, text="off", command=self.off_button)
        self.button2.pack()

        self.radio = ctk.CTkRadioButton(self, text="Status",
                                        border_width_unchecked=2,
                                        border_width_checked=12,
                                        fg_color="red",
                                        border_color="grey30",
                                        state='disabled',
                                        text_color_disabled="grey90",
                                        )
        self.radio.pack(padx=5, pady=5)

    def on_button(self):
        self.radio.select()

    def off_button(self):
        self.radio.deselect()


if __name__ == "__main__":
    app = App()
    app.mainloop()

