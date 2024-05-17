# Benjamin Waters
# Developed for SALER Research GUI
# may be very useful elsewhere

import tkinter as tk
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np

class CustomToolbar(NavigationToolbar2Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.unbind('<Button-1>')  # left mouse
        self.unbind('<B1-Motion>')  # left mouse motion
        self.unbind_all('<MouseWheel>')  # mouse wheel

class LineInfo:
    def __init__(self, data_x, data_y, linestyle='-', linewidth=1, color='b', label=None, alpha=1.0):
        self.data_x = data_x
        self.data_y = data_y
        self.linestyle = linestyle  # use matplot defaults
        self.linewidth = linewidth
        self.color = color  # matplot defaults or hex: '#FFFFFF'
        self.label = label
        self.alpha = alpha  # opacity

class StraightLine:
    def __init__(self, point, direction='V', linestyle='-', linewidth=1, color='b', label=None, alpha=1.0):
        self.point = point
        if direction == 'V' or direction == 'H':
            self.direction = direction  # only V or H
        else:
            self.direction = 'V'
        self.linestyle = linestyle  # use matplot defaults
        self.linewidth = linewidth
        self.color = color  # matplot defaults or hex: '#FFFFFF'
        self.label = label
        self.alpha = alpha  # opacity

    def set_point(self, new_point):
        self.point = new_point

class DynamicGraphWidget(tk.Frame):
    def __init__(self, parent, figsize=(5, 4), dpi=100,
                 title='Graph',
                 x_label="x-axis",
                 y_label="y-axis",
                 annotate=True,
                 legend=False,
                 custom_tools=False,
                 origin_lines=False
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
        self.grid_value = True
        self.origin_lines = origin_lines
        self._drag_data = {"x": 0, "y": 0}
        self.custom_tools = custom_tools

        self.figure = Figure(figsize=figsize, dpi=dpi)
        self.ax = self.figure.add_subplot(111)

        self.draw_plot()

        self.home_xlim = self.ax.get_xlim()  # initial x limit
        self.home_ylim = self.ax.get_ylim()  # initial y limit

        # Create and add canvas to the frame
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # set up custom bindings and actions
        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.update()
        self.toolbar.pack_forget()  # hides the toolbar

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

    # data functions ---------------------------------------------------------------------------------------

    # redraw plot used for any large redrawing steps such as changing data, backgrounds, axes, labels, etc
    def draw_plot(self):
        self.ax.clear()

        if self.origin_lines:
            self.ax.axvline(0, color='black', linewidth=1, alpha=0.7)
            self.ax.axhline(0, color='black', linewidth=1, alpha=0.7)

        for line in self.lines:
            try:
                self.ax.plot(line.data_x, line.data_y,
                             linestyle=line.linestyle,
                             linewidth=line.linewidth,
                             color=line.color,
                             alpha=line.alpha,
                             label=line.label)
            except Exception as e:
                print(f"An Error has occurred when updating the plot:\n{e}")

        for line in self.straight_lines:
            try:
                if line.direction == 'V':
                    self.ax.axvline(line.point,
                                    linestyle=line.linestyle,
                                    linewidth=line.linewidth,
                                    color=line.color,
                                    alpha=line.alpha,
                                    label=line.label)
                elif line.direction == 'H':
                    self.ax.axhline(line.point,
                                    linestyle=line.linestyle,
                                    linewidth=line.linewidth,
                                    color=line.color,
                                    alpha=line.alpha,
                                    label=line.label)

            except Exception as e:
                print(f"An Error has occurred when updating the plot:\n{e}")

        if self.annotate:
            self.ax.set_title(self.title)
            self.ax.set_xlabel(self.x_label)
            self.ax.set_ylabel(self.y_label)

        if self.legend:
            self.ax.legend()
        self.ax.grid(self.grid_value)

    # def add_line(self, new_line: LineInfo):
    #     if len(new_line.data_x) != len(new_line.data_y):
    #         raise ValueError("data_x and data_y must have same length")
    #     self.lines.append(new_line)
    #     self.draw_plot()
    #     # get the new limits
    #     self.initial_xlim = self.ax.get_xlim()
    #     self.initial_ylim = self.ax.get_ylim()
    #     self.canvas.draw_idle()

    def add_straight_line(self, new_line: StraightLine):
        self.straight_lines.append(new_line)
        self.draw_plot()

    def remove_lines(self):
        self.lines = []
        self.straight_lines = []
        self.draw_plot()

    # configuration functions: -----------------------------------------------------------------------------

    def set_grid_switch(self):
        self.grid_value = self.toggle_switch.get()
        self.draw_plot()
        self.canvas.draw_idle()

    def set_grid_value(self, grid_value: bool):
        self.grid_value = grid_value
        self.draw_plot()

    def set_x_range(self, range: tuple):
        if not isinstance(range, tuple) or not all(isinstance(item, int) for item in range):
            raise TypeError("Expected a tuple of integers")
        self.ax.set_xlim(range[0], range[1])
        self.home_xlim = range

    def extern_update(self):
        self.draw_plot()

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

    def clear_lines(self):
        while self.lines:
            self.remove_line(self.lines[-1])
        self.plot_update()

    def get_lines(self):
        return self.lines


class StaticGraphWidget(tk.Frame):
    def __init__(self,
                 parent,
                 figsize=(1, 1),
                 dpi=100,
                 axis_ticks=False):

        super().__init__(parent)
        self.parent = parent

        self.figure = Figure(figsize=figsize, dpi=dpi)
        self.ax = self.figure.add_subplot(111)

        if not axis_ticks:
            self.ax.set_xticks([])
            self.ax.set_yticks([])

        self.figure.tight_layout()

        # Create and add canvas to the frame
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)


if __name__ == '__main__':
    root = tk.Tk()
    graph = DynamicGraphWidget(root, title='Dynamic Graph Widget Example', figsize=(6,  6), dpi=100, custom_tools=True, origin_lines=True)
    graph.pack(fill=tk.BOTH, expand=True)

    test_x = np.linspace(0, 6.28, 8192)
    test_y = np.sin(10 * test_x) * np.exp(-1 * test_x)

    sine_line = LineInfo(test_x, test_y, label='sine')
    line2 = LineInfo(test_x, -1 * test_y, color='r', linewidth=2, linestyle='--', label='inverted')
    vertical_line1 = LineInfo([1, 1], [-1, 1], color='black', alpha=0.8, label='vert1')
    vertical_line2 = LineInfo([3, 3], [-1, 1], linewidth=10, color='black', alpha=0.3, label='vert2')
    cross = LineInfo([0, 6.28], [-1, 1], color='yellow', alpha=0.2, linewidth=30, label='diag')

    # graph.add_line(sine_line)
    # graph.add_line(line2)
    # graph.add_line(vertical_line2)
    # graph.add_line(vertical_line1)
    # graph.add_line(cross)

    graph.set_grid_value(True)

    actual_vline = StraightLine(3.9, 'V', color='purple', linewidth=2, alpha=0.5)
    actual_hline = StraightLine(0.5, 'H', color='green', linewidth=2, alpha=0.5)

    graph.add_straight_line(actual_hline)
    graph.add_straight_line(actual_vline)

    root.mainloop()
