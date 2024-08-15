

# Benjamin Waters | CSM SALER Research | 8/13/2024

import tkinter as tk

import customtkinter
import customtkinter as ctk
import time
import ctypes

ctk.set_appearance_mode('dark')
ctk.deactivate_automatic_dpi_awareness()

button_appearance = {
    'corner_radius': 0,
    'width': 0,
    'height': 25,
    'fg_color': "grey20",
    'hover_color': "grey24",
    'anchor': 'w',
}
frame_appearance = {
    'corner_radius': 0,
    'border_width': 1,
    'fg_color': "grey20",
    'border_color': "grey30",
}



def add_button(parent_node, **kwargs):
    if parent_node:
        node = parent_node.add_child(parent_node.depth+1, ctk.CTkButton, **kwargs)
        return node

def add_menu(parent_node, **kwargs):
    if parent_node:
        node = parent_node.add_child(parent_node.depth+1, DropMenu, **kwargs)
        return node

def print_branches(node):
    print("  " * node.depth, f"{node.w_type}")
    for child in node.children:
        print_branches(child)

class MenuManager(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        self.configure(**frame_appearance)

        # root node
        self.root = MenuNode(None, 0, None)
        self.root.active_widget = self
        self.top_frame = None
        self.click_regions = []     # if a menu is open and click occurs anywhere outside of this region menus close

        self.canvas = None

        self.winfo_toplevel().bind("<Button-1>", self.close_on_click_out)

    # must be called after all additions are made to the menu system
    def draw_menus(self):
        for child in self.root.children:
            child.draw(self)

        scw = self.root.children[0].active_widget
        scw.update_idletasks()
        x_loc = scw.winfo_rootx() + scw.winfo_width()
        y_loc = scw.winfo_rooty() + scw.winfo_height()

        self.canvas = ctk.CTkCanvas(self.winfo_toplevel(), width=(self.winfo_toplevel().winfo_screenwidth()) * 100, height=0, bg='grey30', highlightthickness=0)
        self.canvas.place(x=0, y=y_loc) # todo get this height dynamically
        #self.canvas.create_line(0, 100, 100, 100, fill='red', width=1)

    def close_menus(self):
        self.root.destroy_children()
        for child in self.root.children:
            child.active_widget.close_drop_menu_frame()
        self.click_regions = []     # reset the regions

    def close_on_click_out(self, event):
        # let the menu actually open
        if len(self.click_regions) == 1:
            return

        # check if the click occured in any region not included in the menu area and if so close
        check_regions = []
        for region in self.click_regions:

            if not (region['x1'] <= event.x_root <= region['x2'] and region['y1'] <= event.y_root <= region['y2']):
                check_regions.append(0)
            else:
                check_regions.append(1)

        if sum(check_regions) == 0:
            self.close_menus()

class DropMenu(ctk.CTkFrame):
    def __init__(self, master, node, text='default', **kwargs):
        super().__init__(master)
        self.master = master
        self.node = node            # gives the drop menu access to its own node
        self.text = text
        self.kwargs = kwargs        # kwargs for the button not the frame

        self.select_color = None
        self.deselect_color = None

        self.menu_button = None
        self.drop_menu_frame = None

    def create_menu_button(self):
        self.menu_button = ctk.CTkButton(self, text=self.text, command=self.open_drop_menu_frame, **self.kwargs)
        self.menu_button.pack(side=self.node.side, anchor=self.node.anchor)

        self.menu_button.configure(**button_appearance) # todo make this not shit

        self.select_color = self.menu_button.cget('hover_color')
        self.deselect_color = self.menu_button.cget('fg_color')

        if self.node.depth != 1:
            self.menu_button.configure(width=100)

        self.menu_button.bind("<Enter>", command=self.on_hover)

    def open_drop_menu_frame(self):
        if not self.drop_menu_frame and len(self.node.children) > 0:

            #self.winfo_toplevel().bind("<Button-1>", self.node.get_root().active_widget.close_on_click_out)

            # indicate the menu is open by changing color:
            self.menu_button.configure(fg_color=self.select_color)

            self.node.parent.set_active_menu(self.node)

            top_level = self.winfo_toplevel()

            # get exact coords for drawing
            if self.node.depth == 1:
                x_loc = (self.winfo_rootx() - top_level.winfo_rootx())
                y_loc = (self.winfo_rooty() - top_level.winfo_rooty() + self.winfo_height())
            else:  # nested case
                x_loc = (self.winfo_rootx() - top_level.winfo_rootx() + self.winfo_width())
                y_loc = (self.winfo_rooty() - top_level.winfo_rooty())

            # # Adjust for multiple monitors
            # user32 = ctypes.windll.user32
            # screen_width = user32.GetSystemMetrics(78)  # SM_CXVIRTUALSCREEN
            # screen_height = user32.GetSystemMetrics(79)  # SM_CYVIRTUALSCREEN
            #
            # # Ensure the menu is placed within the screen bounds
            # x_loc = min(max(0, x_loc), screen_width - self.winfo_width())
            # y_loc = min(max(0, y_loc), screen_height - self.winfo_height())

            # if self.node.depth == 1:
            #     x_loc = self.winfo_rootx() - top_level.winfo_rootx()
            #     y_loc = self.winfo_rooty() - top_level.winfo_rooty() + self.winfo_height() - 1
            # else:  # nested case
            #     x_loc = self.winfo_rootx() - top_level.winfo_rootx() + self.winfo_width() - 3
            #     y_loc = self.winfo_rooty() - top_level.winfo_rooty() - 3

            self.drop_menu_frame = ctk.CTkFrame(top_level, fg_color='green')    # mastered by top level
            self.drop_menu_frame.place_forget()     # hide the frame until the internal widgets are done
            self.drop_menu_frame.configure(**frame_appearance)

            self.draw_children()
            self.menu_button.configure(command=self.close_drop_menu_frame)

            self.update_idletasks()     # force geometry calculation
            # draw the frame after it is filled
            self.drop_menu_frame.place(x=x_loc, y=y_loc)
            self.modify_click_region(self.drop_menu_frame, 'add')

    def modify_click_region(self, component, mod):
        # Get the geometry of component
        if component:
            component.update_idletasks()
            x1 = component.winfo_rootx() - self.winfo_toplevel().winfo_rootx()
            y1 = component.winfo_rooty() - self.winfo_toplevel().winfo_rootx()
            x2 = x1 + component.winfo_width()
            y2 = y1 + component.winfo_height()
            region = {'depth': self.node.depth, 'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2}
        else:
            return

        if mod == 'add':
            self.node.get_root().active_widget.click_regions.append(region)
        if mod == 'remove':
            if region in self.node.get_root().active_widget.click_regions:
                self.node.get_root().active_widget.click_regions.remove(region)

    def close_drop_menu_frame(self):
        self.destroy_children()
        if self.drop_menu_frame:
            self.drop_menu_frame.destroy()
            self.drop_menu_frame = None

            self.menu_button.configure(command=self.open_drop_menu_frame)
        # indicate the menu is closed by changing color:
        self.menu_button.configure(fg_color=self.deselect_color)

        if self.node.parent.active_child_menu and self.node.parent.set_active_menu == self:
            self.node.parent.set_active_menu = None

    def on_hover(self, *args):

        if self.node.parent.active_child_menu:  # top levels only open if already engaged in the menu

            self.open_drop_menu_frame()
        if self.node.depth > 1:

            self.open_drop_menu_frame()

    def draw_children(self):
        if self.drop_menu_frame:
            for child in self.node.children:
                child.draw(self.drop_menu_frame, last=True if self.node.children[-1] == child else False)

    def destroy_children(self):
        self.node.destroy_children()

class MenuNode:
    # this class stores information so widgets can be drawn or destroyed efficiently
    def __init__(self, parent, depth, w_type, tk_top=None, **kwargs):
        self.parent = parent
        self.depth = depth
        self.w_type = w_type        # widget type
        self.info = {'w_type': w_type, 'kwargs': kwargs}    # dictionary for dynamically creating or destroying widgets
        self.children = []          # list of child nodes
        self.active_widget = None   # when a widget is actually created this stores the path to it
        self.tk_top = tk_top        # stores the frame of the menu manager

        self.side = 'left' if self.depth == 1 else 'top'  # tells the menus which way to open
        self.anchor = 'nw'

        self.active_child_menu = None     # sets the active menu at the depth of it's children

    def set_active_menu(self, node):
        if self.active_child_menu and self.active_child_menu != node:
            self.active_child_menu.active_widget.close_drop_menu_frame()
        self.active_child_menu = node

    # adds a node with this node as a parent to the child list
    def add_child(self, depth, w_type, **kwargs):
        node = MenuNode(self, depth, w_type, **kwargs)
        self.children.append(node)
        return node

    def get_root(self):
        current_node = self
        while current_node.parent is not None:
            current_node = current_node.parent
        return current_node

    def draw(self, tk_parent, last=False):
        if self.info['w_type'] == DropMenu:
            self.active_widget = self.info['w_type'](master=tk_parent, node=self, **self.info['kwargs'])
            self.active_widget.create_menu_button()
        elif self.info['w_type'] == ctk.CTkButton:
            self.create_decorator() # add the close all menus logic to a button
            # create the button
            self.active_widget = self.info['w_type'](master=tk_parent, **self.info['kwargs'])
            self.active_widget.configure(**button_appearance)
            self.active_widget.configure(width=100)

        # silly code to make it look nice
        if self.depth == 1:
            pad_x = 0
            pad_y = (0, 0)
        else:
            pad_x = (1, 1)
            pad_y = (1, 0)

        if last:
            pad_y = (1, 2)

        self.active_widget.pack(side=self.side, anchor=self.anchor, padx=pad_x, pady=pad_y)

    def create_decorator(self):
        # pull command out and decorate it with close_menus() for button elements
        if 'command' in self.info['kwargs']:
            original_command = self.info['kwargs']['command']

            def modified_command(*args, **kwargs):
                self.get_root().active_widget.close_menus()
                original_command(*args, **kwargs)

            self.info['kwargs']['command'] = modified_command
        else:
            # otherwise, just add a default command for if the user hasn't added one yet
            def default_command(*args, **kwargs):
                self.get_root().active_widget.close_menus()
            self.info['kwargs']['command'] = default_command

    def destroy_children(self):
        # recursively destroy all children
        self.active_child_menu = None
        for child in self.children:
            child.destroy_children()
            if child.active_widget is not None and child.w_type == DropMenu:
                if child.active_widget.drop_menu_frame:

                    child.active_widget.modify_click_region(child.active_widget, 'remove')
                    child.active_widget.drop_menu_frame.destroy()

            if self.depth < 1:  # don't want to destroy top level children
                return

            if child.active_widget:
                child.active_widget.destroy()
            child.active_widget = None


if __name__ == '__main__':
    root = ctk.CTk()
    root.geometry('800x600')
    root.title('Menu Bar 3')

    menu = MenuManager(root)
    menu.pack(side='top', anchor='nw')

    counter = [0]
    def pr(*args):
        print(f"something: {counter[0]}")
        counter[0] += 1


    File = add_menu(menu.root, text="File")
    new = add_button(File, text="New ...")
    open_conf = add_button(File, text="Open Config ...")
    open_recent = add_menu(File, text="Open Recent")
    add_button(open_recent, text="Recent 1")
    add_button(open_recent, text="Recent 2")
    add_button(open_recent, text="Recent 3")
    add_button(open_recent, text="More ... ")
    save = add_button(File, text="Save")
    save_as = add_button(File, text="Save as ...")
    manage = add_menu(File, text="Manage")
    add_button(manage, text="Manage 1")
    add_button(manage, text="Manage 2")
    add_button(manage, text="Manage 3", command=pr)
    add_button(manage, text="Manage 4", command=pr)
    exit_b = add_button(File, text="Exit")

    Edit = add_menu(menu.root, text="Edit")
    undo = add_button(Edit, text="Undo")
    redo = add_button(Edit, text="redo")

    NestTest = add_menu(menu.root, text="Nest Test")
    nested_1 = add_menu(NestTest, text="Nested 1")
    nested_2 = add_menu(nested_1, text="Nested 2")
    nested_3 = add_menu(nested_2, text="Nested 3")
    nested_4 = add_menu(nested_2, text="Nested 4")
    nested_5 = add_menu(nested_2, text="Nested 5")

    navigate = add_menu(menu.root, text="Navigate")
    windows = add_menu(menu.root, text="Windows")
    about = add_menu(menu.root, text="about")

    add_button(about, text="test1")

    print_branches(menu.root)

    menu.draw_menus()


    from TracePage import TracePage

    page = TracePage(root)
    page.pack(side='bottom', anchor='nw', expand=True, fill='both')

    root.mainloop()



