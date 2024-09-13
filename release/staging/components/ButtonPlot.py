# Benjamin Waters | CSM SALER Research

import customtkinter as ctk
import tkinter as tk

import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from components.GraphWidgets import DynamicGraphWidget

class ButtonPlotWidget(ctk.CTkFrame):
    instance_count = 0  # Class variable to keep track of instances

    def __init__(self,
                 parent,
                 figsize=(1, 1),
                 dpi=100,
                 base_color='#EFEFEF',
                 hover_color='#DCDCDC',
                 selected_color='#66CDAA',
                 selected_hover_color='#50B090',
                 is_selected=False,
                 title=None,
                 title_size=12,
                 init_lines=None,
                 command=None
                 ):
        super().__init__(parent, corner_radius=5, fg_color=base_color)
        self.parent = parent

        # Unique ID for each instance
        self.id = ButtonPlotWidget.instance_count
        ButtonPlotWidget.instance_count += 1

        # variables

        self.base_color = base_color
        self.hover_color = hover_color
        self.selected_color = selected_color
        self.selected_hover_color = selected_hover_color
        self.is_selected = is_selected
        self.title = title
        self.title_size = title_size
        self.command = command

        # setup

        self.figure = Figure(figsize=figsize, dpi=dpi)
        self.ax = self.figure.add_subplot(111)

        self.ax.set_xticks([])
        self.ax.set_yticks([])

        self.figure.tight_layout()
        self.figure.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)

        # Add the title using ax.text at a custom position
        if self.title is not None:
            self.ax.text(0.01, 0.99, self.title, ha='left', va='top', transform=self.ax.transAxes, fontsize=self.title_size)

        # Create and add canvas to the frame
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.grid(row=0, column=0, padx=5, pady=5, sticky='nsew')

        self.canvas_widget.bind("<Enter>", self.on_hover)
        self.canvas_widget.bind("<Leave>", self.on_leave)
        self.canvas_widget.bind("<Button-1>", self.on_click)

        # add initial_lines
        self.lines = []
        if init_lines is not None:
            for line in init_lines:
                self.add_line(*line[:2], **line[2])

    # instance management

    def get_id(self):
        return self.id

    def select(self):
        self.is_selected = True
        self.on_leave()     # same logic

    def deselect(self):
        self.is_selected = False
        self.on_leave()

    # button functions -----------------------------------------------------------------------------------------------

    def on_hover(self, *args):
        self.set_color(self.hover_color, self.selected_hover_color)

    def on_leave(self, *args):
        self.set_color(self.base_color, self.selected_color)

    def on_click(self, *args):
        self.set_color(self.selected_hover_color, self.hover_color)
        self.is_selected = not self.is_selected
        if self.command is not None:
            self.command(self.id, self.is_selected)

    def set_color(self, selected_color, unselected_color):
        if not self.is_selected:
            self.configure(fg_color=selected_color)
        else:
            self.configure(fg_color=unselected_color)

    # line management ------------------------------------------------------------------------------------------------

    def plot_update(self):
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas.draw()

    def add_line(self, x_data, y_data, **kwargs):
        line, = self.ax.plot(x_data, y_data, **kwargs)
        self.lines.append(line)
        self.plot_update()

    def remove_line(self, line):
        if line in self.lines:
            line.remove()
            self.lines.remove(line)
            self.canvas.draw()

    def clear_lines(self):
        while self.lines:
            self.remove_line(self.lines[-1])

    def get_lines(self):
        return self.lines

    # Destroy method -----------------------------------------------------------------------------------------------

    def destroy(self):
        self.clear_lines()
        # Destroy the canvas
        self.canvas.get_tk_widget().destroy()
        self.figure.clear()
        self.figure.clf()
        super().destroy()


if __name__ == '__main__':

    def test_command(*args):
        id = args[0]
        lines = []
        for button in button_plots:
            if button.get_id() != id:
                button.deselect()
            else:
                lines = button.get_lines()

        dyn_graph.clear_lines()
        dyn_graph.ax.set_title(f'ButtonPlot ID: {id}')
        for line in lines:
            x_data = line.get_xdata()
            y_data = line.get_ydata()
            dyn_graph.add_line(x_data, y_data, color=line.get_color(), label=line.get_label())
        dyn_graph.plot_update()


    root = tk.Tk()
    root.geometry('370x450')
    root.title('ButtonPlot Demo')

    button_plots = []

    base_dom = np.linspace(0, 62.8, 1000)

    init_lines1 = [
        (base_dom, np.sin(base_dom/10), {'color': 'blue', 'label': 'Sine'}),
        (base_dom, np.exp(-0.1 * base_dom)*np.cos(base_dom), {'color': 'red', 'label': 'Decay'}),
        (base_dom, 0.005*np.exp(0.1 * base_dom)*np.cos(base_dom), {'color': 'green', 'label': 'Growth'})
    ]

    button_plot1 = ButtonPlotWidget(root, figsize=(1, 1), init_lines=init_lines1, command=test_command)
    button_plot1.grid(row=0, column=0, padx=2, pady=2, sticky='w')
    button_plots.append(button_plot1)

    init_lines2 = [
        (base_dom, np.cos(base_dom / 5), {'color': 'purple', 'label': 'Cosine'}),
        (base_dom, np.exp(-0.05 * base_dom) * np.sin(base_dom), {'color': 'orange', 'label': 'Damped Sine'}),
        (base_dom, -0.002 * np.exp(0.1 * base_dom) * np.sin(base_dom), {'color': 'brown', 'label': 'Negative Growth'})
    ]

    button_plot2 = ButtonPlotWidget(root, figsize=(1, 1), init_lines=init_lines2, command=test_command)
    button_plot2.grid(row=0, column=1, padx=2, pady=2, sticky='w')
    button_plots.append(button_plot2)

    init_lines3 = [
        (base_dom, np.tan(base_dom / 10), {'color': 'cyan', 'label': 'Tangent'}),
        (base_dom, np.sinh(base_dom / 15), {'color': 'magenta', 'label': 'Hyperbolic Sine'}),
        (base_dom, -0.005 * np.exp(0.05 * base_dom) * np.sin(base_dom / 3),
         {'color': 'yellow', 'label': 'Modified Growth'})
    ]

    button_plot3 = ButtonPlotWidget(root, figsize=(1, 1), init_lines=init_lines3, command=test_command)
    button_plot3.grid(row=0, column=2, padx=2, pady=2, sticky='w')
    button_plots.append(button_plot3)


    dyn_graph_frame = ctk.CTkFrame(root, fg_color='grey', corner_radius=5)
    dyn_graph_frame.grid(row=2, column=0, columnspan=3, padx=2, pady=2, sticky='nsew')

    dyn_graph = DynamicGraphWidget(dyn_graph_frame, figsize=(3.5, 3), annotate=False)
    dyn_graph.grid(row=0, column=0, padx=5, pady=5, sticky='nsew')


    root.mainloop()




