
import tkinter as tk
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np


class CustomToolbar(NavigationToolbar2Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.unbind('<Button-1>')  # unbind left mouse click
        self.unbind('<B1-Motion>')  # unbind left mouse motion
        self.unbind_all('<MouseWheel>')  # unbind mouse wheel


class LineInfo:
    def __init__(self, data_x, data_y, linestyle='-', linewidth=1, color='b', label=None, alpha=1.0):
        self.data_x = data_x
        self.data_y = data_y
        self.linestyle = linestyle
        self.linewidth = linewidth
        self.color = color
        self.label = label
        self.alpha = alpha


class StraightLine:
    def __init__(self, point, direction='V', linestyle='-', linewidth=1, color='b', label=None, alpha=1.0):
        self.point = point
        self.direction = direction
        self.linestyle = linestyle
        self.linewidth = linewidth
        self.color = color
        self.label = label
        self.alpha = alpha


class DynamicGraphWidget(tk.Frame):
    def __init__(self, parent, figsize=(5, 4), dpi=100,
                 title='Graph', x_label="x-axis", y_label="y-axis",
                 annotate=True, legend=False, custom_tools=False, origin_lines=False):
        super().__init__(parent)
        self.parent = parent

        self.title = title
        self.x_label = x_label
        self.y_label = y_label
        self.annotate = annotate
        self.legend = legend
        self.custom_tools = custom_tools
        self.origin_lines = origin_lines

        self.figure = Figure(figsize=figsize, dpi=dpi)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.update()
        self.toolbar.pack_forget()

        self.lines = []
        self.draggable_lines = []
        self.active_line = None

        # Bindings for interactive features
        self.canvas_widget.bind("<Double-Button-1>", self.home)
        self.canvas_widget.bind("<ButtonPress-1>", self.pan_start)
        self.canvas_widget.bind("<B1-Motion>", self.pan_move)
        self.canvas_widget.bind("<MouseWheel>", self.zoom_with_scroll)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)
        self.canvas.mpl_connect('button_press_event', self.on_pick)
        self.canvas.mpl_connect('button_release_event', self.on_release)

        # Initialize plot elements
        self.draw_plot()

    def home(self, event):
        self.ax.set_xlim(self.initial_xlim)
        self.ax.set_ylim(self.initial_ylim)
        self.canvas.draw_idle()

    def pan_start(self, event):
        """ Record the starting point for the pan if no line is active """
        if not self.active_line:
            self._drag_data = {"x": event.x, "y": event.y}

    def pan_move(self, event):
        """ Pan the view based on the mouse movement if no line is active """
        if not self.active_line and hasattr(self, '_drag_data'):
            dx = event.x - self._drag_data["x"]
            dy = event.y - self._drag_data["y"]
            self._drag_data["x"] = event.x
            self._drag_data["y"] = event.y

            xlim = self.ax.get_xlim()
            ylim = self.ax.get_ylim()

            dx *= (xlim[1] - xlim[0]) / self.figure.bbox.width
            dy *= (ylim[1] - ylim[0]) / self.figure.bbox.height

            self.ax.set_xlim(xlim[0] - dx, xlim[1] - dx)
            self.ax.set_ylim(ylim[0] + dy, ylim[1] + dy)

            self.canvas.draw_idle()

    def zoom_with_scroll(self, event):
        """ Zoom the view in or out based on the mouse scroll, if no line is active """
        if not self.active_line:
            x, y = self.ax.get_xlim(), self.ax.get_ylim()
            base_scale = 1.1
            scale_factor = 1 / base_scale if (event.num == 5 or event.delta == -120) else base_scale
            new_width = (x[1] - x[0]) * scale_factor
            new_height = (y[1] - y[0]) * scale_factor
            self.ax.set_xlim([x[0] + new_width / 2 - (x[1] - x[0]) / 2, x[1] - new_width / 2 + (x[1] - x[0]) / 2])
            self.ax.set_ylim([y[0] + new_height / 2 - (y[1] - y[0]) / 2, y[1] - new_height / 2 + (y[1] - y[0]) / 2])
            self.canvas.draw_idle()

    # Include all other methods: on_pick, on_motion, on_release, update_cursor, draw_plot, add_line, add_draggable_line
    def on_pick(self, event):
        """ Attempt to pick a line for dragging """
        if event.xdata is not None:
            for line, x_pos in self.draggable_lines:
                if abs(event.xdata - x_pos) <= 0.1:
                    self.active_line = line
                    self.canvas_widget.config(cursor='sb_h_double_arrow')
                    return  # Exit after finding the line

    def on_motion(self, event):
        """ Handle dragging of active line or hover cursor changes """
        if self.active_line and event.xdata is not None:
            self.active_line.set_xdata(event.xdata)
            for i, (line, x_pos) in enumerate(self.draggable_lines):
                if line == self.active_line:
                    self.draggable_lines[i] = (line, event.xdata)
            self.canvas.draw_idle()
        else:
            self.update_cursor(event)

    def on_release(self, event):
        """ Release active line """
        self.active_line = None
        self.canvas_widget.config(cursor='')

    def update_cursor(self, event):
        """ Update cursor if near draggable line """
        for line, x_pos in self.draggable_lines:
            if event.xdata is not None and abs(event.xdata - x_pos) <= 0.1:
                self.canvas_widget.config(cursor='sb_h_double_arrow')
                return
        self.canvas_widget.config(cursor='')

    def draw_plot(self):
        """ Redraw the entire plot """
        self.ax.clear()
        if self.origin_lines:
            self.ax.axvline(0, color='black', linewidth=1, alpha=0.7)
            self.ax.axhline(0, color='black', linewidth=1, alpha=0.7)

        for line in self.lines:
            self.ax.plot(line.data_x, line.data_y,
                         linestyle=line.linestyle,
                         linewidth=line.linewidth,
                         color=line.color,
                         alpha=line.alpha,
                         label=line.label)

        if self.annotate:
            self.ax.set_title(self.title)
            self.ax.set_xlabel(self.x_label)
            self.ax.set_ylabel(self.y_label)

        if self.legend:
            self.ax.legend()
        self.ax.grid(True)  # Always show grid for simplicity
        self.canvas.draw_idle()

    def add_line(self, new_line: LineInfo):
        """ Add a new line to the plot """
        self.lines.append(new_line)
        self.draw_plot()

    def add_draggable_line(self, x_position):
        """ Add a vertical line that can be dragged """
        line = self.ax.axvline(x_position, color='r', picker=5, linewidth=2)
        self.draggable_lines.append((line, x_position))
        self.canvas.draw_idle()

if __name__ == '__main__':
    root = tk.Tk()
    graph_widget = DynamicGraphWidget(root, title='Interactive Graph Widget', custom_tools=True, origin_lines=True)
    graph_widget.pack(fill=tk.BOTH, expand=True)

    # Test lines for plot
    test_x = np.linspace(0, 10, 100)
    test_y = np.sin(test_x)
    line_info = LineInfo(test_x, test_y, label='Sine Wave')
    graph_widget.add_line(line_info)
    graph_widget.add_draggable_line(3)
    graph_widget.add_draggable_line(7)

    root.mainloop()
