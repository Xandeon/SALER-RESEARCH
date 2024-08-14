

import tkinter as tk
import customtkinter as ctk
import time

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

        self.configure(corner_radius=0, border_width=1, border_color="grey", fg_color="grey30")

        self.menu_tree_root = MenuNode(None, 0, None, self)
        self.menus = []
        self.active_menu = None  # Track the currently active (open) menu

    def add_menu(self, text, nested_parent=None):
        menu_type = ContextMenu
        info = {'text': text}
        if nested_parent is None:
            node = self.menu_tree_root.add_child(self.menu_tree_root, self.menu_tree_root.depth+1, menu_type, tk_top=self, **info)
            top_menu = node.info['w_type'](self, **node.info['info'])
            top_menu.set_node(node)
            top_menu.pack(side='left', anchor='nw', pady=(0, 1))
            node.active_widget = top_menu
            self.menus.append(top_menu)
        else:
            info['nested'] = True
            node = nested_parent.add_child(nested_parent, nested_parent.depth+1, menu_type, tk_top=self, **info)
        return node

    def add_menu_button(self, menu_node, **kwargs):
        menu_node.add_child(menu_node, menu_node.depth+1, ctk.CTkButton, tk_top=self, **kwargs)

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

class MenuNode:
    def __init__(self, parent, depth, item, tk_top, **kwargs):
        self.parent = parent
        self.depth = depth
        self.tk_top = tk_top
        self.info = {'w_type': item, 'info': kwargs}
        self.children = []
        self.active_widget = None

    def print_branches(self, node):
        print(f"{node.depth}" + "-" * node.depth + f"{node.info}")
        for child in node.children:
            self.print_branches(child)

    def add_child(self, parent, depth, item, **kwargs):
        child_node = MenuNode(parent, depth, item, **kwargs)
        self.children.append(child_node)
        return child_node

    def get_parent(self):
        return self.parent

    def get_children(self):
        return self.children


class ContextMenu(ctk.CTkFrame):
    def __init__(self, parent, text, nested=False):
        super().__init__(parent)
        self.parent = parent
        self.node = None
        self.text = text
        self.nested = nested        # tells the menu if it is a menu item in another menu

        self.configure(corner_radius=0, fg_color="grey30")

        self.menu_button = None
        self.select_color = None
        self.deselect_color = None

        self.menu_drop_frame = None
        self.menu_items = []
        self.active_sub_menu = None
        self.bind_id = None  # stores the id for the bind function that will close the drop menu
        self.create_menu_button()

    def set_active_nested_menu(self, sub_menu):
        if self.nested:
            if self.active_sub_menu and self.active_sub_menu != sub_menu:
                self.active_sub_menu.close_all_menus()
            self.active_sub_menu = sub_menu

    def set_node(self, node):
        self.node = node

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
            self.node.tk_top.set_active_menu(self)

        if not self.menu_drop_frame:    # only open if it is not already open


            top_level = self.node.tk_top.winfo_toplevel()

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

            # create the buttons in the dropdown
            iteration = 0
            children = self.node.get_children()
            for child in children:
                widget = child.info['w_type'](self.menu_drop_frame, **child.info['info'])
                if child.info['w_type'] == ContextMenu:
                    widget.menu_button.configure(text=widget.text + " >")
                    widget.set_node(child)
                    widget.menu_button.configure(width=100, anchor='w')
                    child.active_widget = widget
                if child.info['w_type'] == ctk.CTkButton:
                    widget.configure(**common_kwargs)
                    widget.configure(width=100, anchor='w')  # makes it look nice
                    child.active_widget = widget

                if iteration == 0:
                    v_pad = (1, 0)
                elif iteration == len(self.node.get_children()) - 1:
                    v_pad = (0, 1)
                else:
                    v_pad = (0, 0)

                widget.pack(side='top', anchor='nw', pady=v_pad, padx=1, ipady=0, ipadx=0)
                iteration += 1

    def close_menu_on_click(self, event):
        if self.menu_drop_frame:
            # Get the geometry of the menu frame
            x1 = self.menu_drop_frame.winfo_rootx()
            y1 = self.menu_drop_frame.winfo_rooty()
            x2 = x1 + self.menu_drop_frame.winfo_width()
            y2 = y1 + self.menu_drop_frame.winfo_height()

            # close if the click is outside the bounds of the menu
            if not (x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2):
                self.node.tk_top.close_all_menus()
                self.close_menu_drop_frame()

    def close_menu_drop_frame(self, *args):
        if self.menu_drop_frame:
            self.menu_drop_frame.destroy()
            self.menu_drop_frame = None

            # reset the color to indicate not selected
            self.menu_button.configure(fg_color=self.deselect_color)

            if not self.nested and self.parent.active_menu == self:
                self.node.tk_top.active_menu = None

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
        if not self.nested and self.node.tk_top.active_menu is not None:
            self.node.tk_top.set_active_menu(self)
            self.open_menu_drop_frame()
        if self.nested:
            #self.node.parent.active_widget.set_active_nested_menu(self)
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


if __name__ == '__main__':
    root = ctk.CTk()
    root.geometry('800x600')
    root.title("Menu Bar Demo")

    menu = MenuBar(root)
    menu.pack(side='left', anchor='nw', fill='x', expand=True)

    counter = [0]
    def pr(*args):
        print(f"something: {counter[0]}")
        counter[0] += 1
        menu.close_all_menus()

    File = menu.add_menu("File")
    menu.add_menu_button(File, text="New...", command=pr)
    menu.add_menu_button(File, text="Open Config...", command=pr)
    Recents = menu.add_menu("Open Recent", File)
    menu.add_menu_button(Recents, text="Recent 1", command=pr)
    menu.add_menu_button(Recents, text="Recent 2", command=pr)
    menu.add_menu_button(Recents, text="Recent 3", command=pr)
    menu.add_menu_button(Recents, text="More...", command=pr)
    menu.add_menu_button(File, text="Save", command=pr)
    menu.add_menu_button(File, text="Save as...", command=pr)
    Properties = menu.add_menu("Properties", File)
    menu.add_menu_button(Properties, text="Button 1", command=pr)
    menu.add_menu_button(Properties, text="Button 2", command=pr)
    menu.add_menu_button(Properties, text="Button 3", command=pr)
    menu.add_menu_button(File, text="Exit", command=pr)

    Edit = menu.add_menu("Edit")
    View = menu.add_menu("View")
    Navigate = menu.add_menu("Navigate")
    Window = menu.add_menu("Window")

    menu.menu_tree_root.print_branches(menu.menu_tree_root)



    root.mainloop()