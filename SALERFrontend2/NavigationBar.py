
# Benjamin Waters | CSM SALER Research | 8/12/2024

import tkinter as tk
import customtkinter as ctk

common_kwargs = {
    'corner_radius': 0,
    'width': 0,
    'height': 25,
    'fg_color': "grey30"
}

class MenuBar(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent

        self.configure(corner_radius=0, border_width=1, border_color="grey")
        self.menus = {}
        self.active_menu = None  # Track the currently active (open) menu

    def add_menu(self, text):
        new_menu = ContextMenu(self, text)
        self.menus[text] = new_menu
        self.menus[text].pack(side='left', anchor='nw')
        return new_menu

    def set_active_menu(self, menu):
        # Close the currently active menu if it exists
        if self.active_menu and self.active_menu != menu:
            self.active_menu.close_all_menus()
        self.active_menu = menu

    def close_all_menus(self):
        # Close all menus recursively
        if self.active_menu:
            self.active_menu.close_all_menus()
            self.active_menu = None


class ContextMenu(ctk.CTkFrame):
    def __init__(self, parent, text, nested=False):
        super().__init__(parent)
        self.parent = parent
        self.text = text
        self.nested = nested        # tells the menu if it is a menu item in another menu

        self.configure(corner_radius=0)

        self.menu_button = None
        self.select_color = None
        self.deselect_color = None

        self.menu_drop_frame = None
        self.menu_items = []
        self.bind_id = None  # stores the id for the bind function that will close the drop menu
        self.create_menu_button()

    def create_menu_button(self):
        self.menu_button = ctk.CTkButton(self, text=self.text, **common_kwargs, command=self.open_menu_drop_frame)
        self.menu_button.pack(side='left', anchor='nw')
        self.menu_button.bind("<Enter>", self.on_hover)

        if self.nested:
            self.menu_button.bind("<Leave>", self.on_leave_nested)

        # store the color attributes for indicator use
        self.select_color = self.menu_button.cget('hover_color')
        self.deselect_color = self.menu_button.cget('fg_color')

    def open_menu_drop_frame(self):
        # Set this menu as the active menu in the MenuBar
        if not self.nested:
            self.parent.set_active_menu(self)

        if not self.menu_drop_frame:    # only open if it is not already open

            top_level = self.winfo_toplevel()

            if not self.nested:
                x_loc = self.winfo_rootx() - top_level.winfo_rootx()
                y_loc = self.winfo_rooty() - top_level.winfo_rooty() + self.winfo_height()
            else:  # nested case
                x_loc = self.winfo_rootx() - top_level.winfo_rootx() + self.winfo_width() - 3
                y_loc = self.winfo_rooty() - top_level.winfo_rooty() - 3

            top_level = self.winfo_toplevel()

            self.menu_drop_frame = ctk.CTkFrame(top_level, corner_radius=0, border_width=1, border_color="grey", fg_color="grey30")
            self.menu_drop_frame.place(x=x_loc, y=y_loc-1)
            self.bind_id = top_level.bind("<Button-1>", self.close_menu_on_click)

            # set the button color to indicate the selection
            self.menu_button.configure(fg_color=self.select_color)

            for widget in self.menu_items:

                copy = copy_widget(widget, self.menu_drop_frame)
                copy.pack(side='top', anchor='nw', pady=1, padx=1, ipady=0, ipadx=0)
            # # create the buttons in the dropdown
            # iteration = 0
            # for key in self.menu_items:
            #     name = self.menu_items[key][0]
            #     kwargs = self.menu_items[key][1]
            #     w_type = self.menu_items[key][2]
            #
            #     if w_type == 'b':
            #         widget = ctk.CTkButton(self.menu_drop_frame, text=name, **kwargs)
            #         widget.configure(**common_kwargs)  # makes it look nice
            #         widget.configure(width=100, anchor='w')     # makes it look nice
            #     elif w_type == 'cm':
            #         widget = ContextMenu(self.menu_drop_frame, text=name + "\t >", nested=True)
            #         widget.menu_button.configure(width=100, anchor='w')
            #     else:
            #         continue
            #
            #     if iteration == 0:
            #         vpad = (1, 0)
            #     elif iteration == len(self.menu_items) - 1:
            #          vpad = (0, 1)
            #     else:
            #          vpad = (0, 0)
            #
            #     widget.pack(side='top', anchor='nw', pady=vpad, padx=1, ipady=0, ipadx=0)
            #     iteration += 1

    def close_menu_on_click(self, event):
        if self.menu_drop_frame:
            # Get the geometry of the menu frame
            x1 = self.menu_drop_frame.winfo_rootx()
            y1 = self.menu_drop_frame.winfo_rooty()
            x2 = x1 + self.menu_drop_frame.winfo_width()
            y2 = y1 + self.menu_drop_frame.winfo_height()

            # close if the click is outside the bounds of the menu
            if not (x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2):
                self.close_menu_drop_frame()

    def close_menu_drop_frame(self, *args):
        if self.menu_drop_frame:
            self.menu_drop_frame.destroy()
            self.menu_drop_frame = None

            # reset the color to indicate not selected
            self.menu_button.configure(fg_color=self.deselect_color)

            if not self.nested and self.parent.active_menu == self:
                self.parent.active_menu = None

        # Unbind the specific handler for closing the menu
        if self.bind_id:
            self.winfo_toplevel().unbind("<Button-1>", self.bind_id)
            self.bind_id = None

    def close_all_menus(self):
        # Close this menu and all child menus recursively
        if self.menu_drop_frame:
            for child in self.menu_drop_frame.winfo_children():
                if isinstance(child, ContextMenu):
                    child.close_all_menus()
            self.close_menu_drop_frame()

    def on_hover(self, *args):
        # only runs if one menu element is already active
        if not self.nested and self.parent.active_menu is not None:
            self.parent.set_active_menu(self)
            self.open_menu_drop_frame()
        if self.nested:
            self.open_menu_drop_frame()

    def on_leave_nested(self, event):
        if self.menu_drop_frame:
            # Get the geometry of the menu frame
            x1 = self.menu_drop_frame.winfo_rootx()
            y1 = self.menu_drop_frame.winfo_rooty()
            x2 = x1 + self.menu_drop_frame.winfo_width()
            y2 = y1 + self.menu_drop_frame.winfo_height()

            # close if the click is outside the bounds of the menu
            if not (x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2):
                self.close_menu_drop_frame()

    def add_nested_menu(self, text, **kwargs):
        nested_menu = ContextMenu(self.menu_drop_frame, text=text + "\t >", nested=True)
        nested_menu.menu_button.configure(width=100, anchor='w')
        self.menu_items.append(nested_menu)
        return nested_menu

    def add_menu_button(self, text, **kwargs):
        widget = ctk.CTkButton(self.menu_drop_frame, text=text, **kwargs)
        widget.configure(**common_kwargs)  # makes it look nice
        widget.configure(width=100, anchor='w')  # makes it look nice
        self.menu_items.append(widget)


def copy_widget(widget, new_parent):
    # Retrieve the widget's configuration
    try:
        config = widget.configure()
    except AttributeError as e:
        print(f"Error: {e}")
        return None

    if config is None:
        print("Configuration is None, cannot copy widget.")
        return None

    # Determine the type of the widget
    widget_type = type(widget)

    # Create a new widget of the same type in the new parent
    try:
        new_widget = widget_type(new_parent)
    except Exception as e:
        print(f"Error creating new widget: {e}")
        return None

    # Apply the configuration to the new widget
    for key, value in config.items():
        try:
            new_widget.configure({key: value[-1]})
        except Exception as e:
            print(f"Error applying configuration '{key}': {e}")

    return new_widget

if __name__ == '__main__':
    root = ctk.CTk()
    root.geometry('800x600')
    root.title("Menu Bar Demo")

    counter = [0]
    def pr(*args):
        print(f"something: {counter[0]}")
        counter[0] += 1


    menu = MenuBar(root)
    menu.pack(side='left', anchor='nw')

    file_menu = menu.add_menu("File")
    edit_menu = menu.add_menu("Edit")
    view_menu = menu.add_menu("View")
    nav_menu = menu.add_menu("Navigate")

    file_menu.add_menu_button("New...", command=pr)


    # menu.menus["cheese?"].add_menu_item("Open Config...", command=pr)
    # menu.menus["cheese?"].add_nested_menu("Open Recent", command=pr)
    # menu.menus["cheese?"].add_menu_item('b', "Save Config", command=pr)
    # menu.menus["cheese?"].add_menu_item('b', "Save Config as...", command=pr)
    # menu.menus["cheese?"].add_menu_item('cm', "Properties", command=pr)
    # menu.menus["cheese?"].add_menu_item('b', "Exit", command=pr)
    #
    # menu.add_menu("cheese 2?")
    # menu.menus["cheese 2?"].add_menu_item('cm', "Open Recent 2", command=pr)
    # menu.add_menu("cheese 3?")
    # menu.add_menu("cheese 4?")
    # menu.add_menu("cheese 5?")
    # menu.add_menu("cheese 6?")
    # menu.menus["cheese 6?"].add_menu_item('cm', "Open Recent 3", command=pr)

    root.mainloop()







