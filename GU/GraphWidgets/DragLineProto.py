import tkinter as tk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

class CustomToolbar(NavigationToolbar2Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.unbind('<Button-1>')  # Unbind standard left mouse click
        self.unbind('<B1-Motion>')  # Unbind standard mouse motion with left button pressed

class DynamicGraphWidget(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent

        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)

        # Plot an example line
        self.x = np.linspace(0, 10, 100)
        self.y = np.sin(self.x)
        self.ax.plot(self.x, self.y)

        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)

        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.update()
        self.toolbar.pack_forget()

        # Draggable lines management
        self.draggable_lines = []
        self.active_line = None

        # Connect event handlers for hover and drag functionality
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)
        self.canvas.mpl_connect('button_press_event', self.on_pick)
        self.canvas.mpl_connect('button_release_event', self.on_release)

    def add_draggable_line(self, x_position):
        line = self.ax.axvline(x_position, color='r', picker=5, linewidth=2)
        self.draggable_lines.append((line, x_position))
        self.canvas.draw_idle()

    def remove_draggable_line(self, line):
        self.ax.lines.remove(line)
        self.draggable_lines = [(l, pos) for l, pos in self.draggable_lines if l != line]
        self.canvas.draw_idle()

    def on_pick(self, event):
        for line, x_pos in self.draggable_lines:
            if abs(event.xdata - x_pos) <= 0.1:
                self.active_line = line
                self.canvas_widget.config(cursor='sb_h_double_arrow')
                break

    def on_motion(self, event):
        if self.active_line and event.xdata is not None:
            # Drag the active line
            self.active_line.set_xdata(event.xdata)
            for i, (line, x_pos) in enumerate(self.draggable_lines):
                if line == self.active_line:
                    self.draggable_lines[i] = (line, event.xdata)
            self.canvas.draw_idle()
        else:
            # Change cursor on hover near any draggable line
            for line, x_pos in self.draggable_lines:
                if event.xdata is not None and abs(event.xdata - x_pos) <= 0.1:
                    self.canvas_widget.config(cursor='sb_h_double_arrow')
                    break
            else:
                self.canvas_widget.config(cursor='')

    def on_release(self, event):
        self.active_line = None
        self.canvas_widget.config(cursor='')

if __name__ == '__main__':
    root = tk.Tk()
    graph_widget = DynamicGraphWidget(root)
    graph_widget.pack(fill=tk.BOTH, expand=True)

    # Example usage:
    graph_widget.add_draggable_line(3)
    graph_widget.add_draggable_line(7)
    root.mainloop()
