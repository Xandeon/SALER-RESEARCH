# Benjamin Waters
# Developed for SALER Research GUI
# may be very useful elsewhere

import tkinter as tk
import customtkinter as ctk
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np
import os

class CustomToolbar(NavigationToolbar2Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.unbind('<Button-1>')  # left mouse
        self.unbind('<B1-Motion>')  # left mouse motion
        self.unbind_all('<MouseWheel>')  # mouse wheel


class DynamicGraphWidget(tk.Frame):
    def __init__(self, parent, figsize=(5, 4), dpi=100,
                 title='Graph',
                 x_label="x-axis",
                 y_label="y-axis",
                 annotate=True,
                 grid_value=True,
                 legend=False,
                 custom_tools=False,
                 origin_lines=False,
                 axis_ticks=True,       # also disables grid
                 theme_path=None
                 ):

        super().__init__(parent)
        self.parent = parent

        self.title = title
        self.x_label = x_label
        self.y_label = y_label

        self.annotate = annotate
        self.legend = legend
        self.lines = []  # list of lines to plot
        self.straight_lines = []  # list of vertical or horizontal lines to plot
        self.grid_value = grid_value
        self.origin_lines = origin_lines
        self.custom_tools = custom_tools
        self.axis_ticks = axis_ticks
        self.theme_path = theme_path

        self.figure = Figure(figsize=figsize, dpi=dpi)
        self.ax = self.figure.add_subplot(111)

        self.home_xlim = self.ax.get_xlim()  # initial x limit
        self.home_ylim = self.ax.get_ylim()  # initial y limit

        self.ax.grid(self.grid_value)

        # Create and add canvas to the frame
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        if self.theme_path is not None:
            self.load_style(self.theme_path)  # <----------- Theme

        if self.annotate:
            self.ax.set_title(self.title)
            self.ax.set_xlabel(self.x_label)
            self.ax.set_ylabel(self.y_label)

        if not self.axis_ticks:
            self.ax.set_xticks([])
            self.ax.set_yticks([])

        if self.origin_lines:
            self.ax.axvline(0, color='black', linewidth=0.5)
            self.ax.axhline(0, color='black', linewidth=0.5)

        # set up custom bindings and actions
        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.update()
        self.toolbar.pack_forget()  # hides the toolbar

        self._drag_data = {"x": 0, "y": 0}
        self.canvas_widget.bind("<Double-Button-1>", self.home)
        self.canvas_widget.bind("<ButtonPress-1>", self.pan_start)
        self.canvas_widget.bind("<B1-Motion>", self.pan_move)
        self.canvas_widget.bind("<MouseWheel>", self.zoom_with_scroll)

        if(self.custom_tools):
            # Toggle switch for grid
            self.toggle_switch = ctk.CTkSwitch(self, text=u"\u25A6",
                                               font=("Roboto", 26, "normal"),
                                               onvalue=True, offvalue=False,
                                               command=self.set_grid_switch, bg_color='#FFFFFF')

            self.toggle_switch.place(relx=0.95, rely=0.90, anchor='ne')
            if self.grid_value:
                self.toggle_switch.select()

    # movement functions -----------------------------------------------------------------------------------

    def home(self, event):
        self.ax.set_xlim(self.home_xlim)
        self.ax.set_ylim(self.home_ylim)
        self.canvas.draw()

    def pan_start(self, event):
        """ Record the starting point for the pan """
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y

    def pan_move(self, event):
        """ Pan the view based on the mouse movement """
        dx = event.x - self._drag_data["x"]
        dy = event.y - self._drag_data["y"]
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y

        xlim = self.ax.get_xlim()
        ylim = self.ax.get_ylim()

        dx = dx * (xlim[1] - xlim[0]) / self.figure.bbox.width
        dy = dy * (ylim[1] - ylim[0]) / self.figure.bbox.height

        self.ax.set_xlim(xlim[0] - dx, xlim[1] - dx)
        self.ax.set_ylim(ylim[0] + dy, ylim[1] + dy)

        self.canvas.draw_idle()

    def zoom_with_scroll(self, event):
        """ Zoom the view in or out based on the mouse scroll """
        x, y = self.ax.get_xlim(), self.ax.get_ylim()
        base_scale = 1.1

        scale_factor = 1 / base_scale if (event.num == 5 or event.delta == -120) else base_scale

        new_width = (x[1] - x[0]) * scale_factor
        new_height = (y[1] - y[0]) * scale_factor
        self.ax.set_xlim([x[0] + new_width / 2 - (x[1] - x[0]) / 2,
                          x[1] - new_width / 2 + (x[1] - x[0]) / 2])
        self.ax.set_ylim([y[0] + new_height / 2 - (y[1] - y[0]) / 2,
                          y[1] - new_height / 2 + (y[1] - y[0]) / 2])

        self.canvas.draw_idle()

    # configuration functions: -----------------------------------------------------------------------------

    def set_grid_switch(self):
        self.grid_value = self.toggle_switch.get()
        self.ax.grid(self.grid_value)
        self.canvas.draw_idle()

    def set_grid_value(self, grid_value: bool):
        self.grid_value = grid_value
        self.ax.grid(self.grid_value)
        self.canvas.draw_idle()

    def set_x_range(self, range: tuple):
        if not isinstance(range, tuple) or not all(isinstance(item, int) for item in range):
            raise TypeError("Expected a tuple of integers")
        self.ax.set_xlim(range[0], range[1])
        self.home_xlim = range

    # line management ------------------------------------------------------------------------------------------------

    def plot_update(self):
        self.home_xlim = self.ax.get_xlim()
        self.home_ylim = self.ax.get_ylim()
        self.canvas.draw()

    def add_line(self, x_data, y_data, **kwargs):
        line, = self.ax.plot(x_data, y_data, **kwargs)
        self.lines.append(line)
        self.ax.relim()
        self.ax.set_xlim(auto=True)
        self.ax.set_ylim(auto=True)
        self.plot_update()

    def remove_line(self, line):
        if line in self.lines:
            line.remove()
            self.lines.remove(line)
            self.canvas.draw()
        elif line in self.straight_lines:
            line.remove()
            self.straight_lines.remove(line)
            self.canvas.draw()

    def clear_lines(self):
        while self.lines:
            self.remove_line(self.lines[-1])
        while self.straight_lines:
            self.remove_line(self.straight_lines[-1])

    def get_lines(self):
        return self.lines, self.straight_lines

    # for straight lines:

    def add_straight_line(self, point, direction='V', **kwargs):
        if direction == 'V':
            straight_line = self.ax.axvline(point, **kwargs)
        elif direction == 'H':
            straight_line = self.ax.axhline(point, **kwargs)
        else:
            raise TypeError("Expected 'V' or 'H' for direction")
        self.straight_lines.append(straight_line)
        self.canvas.draw()

    # Style Fucntions

    def load_style(self, style_path):
        if not os.path.isfile(style_path):
            raise FileNotFoundError(f"Style file not found: {style_path}")
        plt.style.use(style_path)
        self.apply_style()
        self.canvas.draw_idle()

    def apply_style(self):
        # Retrieve current style parameters
        style_dict = plt.rcParams

        # Apply style to figure and axes
        self.figure.set_facecolor(style_dict['figure.facecolor'])
        self.ax.set_facecolor(style_dict['axes.facecolor'])
        self.ax.title.set_size(style_dict['axes.titlesize'])
        self.ax.xaxis.label.set_color(style_dict['axes.labelcolor'])
        self.ax.yaxis.label.set_color(style_dict['axes.labelcolor'])
        self.ax.xaxis.label.set_size(style_dict['axes.labelsize'])
        self.ax.yaxis.label.set_size(style_dict['axes.labelsize'])
        self.ax.spines['bottom'].set_color(style_dict['axes.edgecolor'])
        self.ax.spines['left'].set_color(style_dict['axes.edgecolor'])
        self.ax.tick_params(axis='x', colors=style_dict['xtick.color'])
        self.ax.tick_params(axis='y', colors=style_dict['ytick.color'])


class StaticGraphWidget(tk.Frame):
    def __init__(self,
                 parent,
                 figsize=(1, 1),
                 dpi=100,
                 axis_ticks=False,
                 theme_path=None
                 ):

        super().__init__(parent)
        self.parent = parent
        self.theme_path = theme_path

        self.figure = Figure(figsize=figsize, dpi=dpi)
        self.ax = self.figure.add_subplot(111)

        if not axis_ticks:
            self.ax.set_xticks([])
            self.ax.set_yticks([])

        #self.figure.tight_layout()

        # Create and add canvas to the frame
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # load theme
        if self.theme_path is not None:
            self.load_style(self.theme_path)  # <----------- Theme


    def load_style(self, style_path):
        if not os.path.isfile(style_path):
            raise FileNotFoundError(f"Style file not found: {style_path}")
        plt.style.use(style_path)
        self.apply_style()
        self.canvas.draw_idle()

    def apply_style(self):
        # Retrieve current style parameters
        style_dict = plt.rcParams

        # Apply style to figure and axes
        self.figure.set_facecolor(style_dict['figure.facecolor'])
        self.ax.set_facecolor(style_dict['axes.facecolor'])
        self.ax.title.set_size(style_dict['axes.titlesize'])
        self.ax.xaxis.label.set_color(style_dict['axes.labelcolor'])
        self.ax.yaxis.label.set_color(style_dict['axes.labelcolor'])
        self.ax.xaxis.label.set_size(style_dict['axes.labelsize'])
        self.ax.yaxis.label.set_size(style_dict['axes.labelsize'])
        self.ax.spines['bottom'].set_color(style_dict['axes.edgecolor'])
        self.ax.spines['left'].set_color(style_dict['axes.edgecolor'])
        self.ax.tick_params(axis='x', colors=style_dict['xtick.color'])
        self.ax.tick_params(axis='y', colors=style_dict['ytick.color'])


if __name__ == '__main__':
    root = tk.Tk()
    graph = DynamicGraphWidget(root, title='Dynamic Graph Widget Example', figsize=(6,  6), dpi=100, annotate=False,
                               custom_tools=False, origin_lines=True, theme_path='themes/basic_dark.mplstyle')
    graph.pack(fill=tk.BOTH, expand=True)

    test_x = np.linspace(0, 6.28, 8192)
    test_y = np.sin(10 * test_x) * np.exp(-1 * test_x)

    graph.add_line(test_x, test_y, color='green', label='sine')
    graph.add_line(test_x, -1 * test_y, color='r', linewidth=2, linestyle='--', label='inverted')
    graph.add_line([1, 1], [-1, 1], color='black', alpha=0.8, label='vert1')
    graph.add_line([3, 3], [-1, 1], linewidth=10, color='black', alpha=0.3, label='vert2')
    graph.add_line([0, 6.28], [-1, 1], color='yellow', alpha=0.2, linewidth=30, label='diag')

    graph.set_grid_value(True)

    graph.add_straight_line(3.9, 'V', color='purple', linewidth=2, alpha=0.5)
    graph.add_straight_line(0.5, 'H', color='green', linewidth=2, alpha=0.5)

    lines, straights = graph.get_lines()
    print(lines)
    print(straights)


    # graph.remove_line(lines[3])
    # graph.remove_line(straights[0])
    #
    # lines, straights = graph.get_lines()
    # print(lines)
    # print(straights)
    #
    # graph.clear_lines()
    #
    # lines, straights = graph.get_lines()
    # print(lines)
    # print(straights)


    root.mainloop()
