
# PyQT5 Reimplementation | Ben Waters | 8/16/2024
import queue
import sys
import time

import numpy as np
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
import pyqtgraph as pg
from PyQt5.QtCore import Qt, QTimer

import ctypes
from ctypes import wintypes

import threading
import tkinter as tk


class DynamicGraphWidget(QWidget):
    def __init__(self, parent=None, title='Graph', x_label="x-axis", y_label="y-axis",
                 annotate=True,
                 grid_value=True,
                 legend=False,
                 origin_lines=False,
                 axis_ticks=True,
                 anti_aliasing=False):
        super().__init__(parent)

        self.title = title
        self.x_label = x_label
        self.y_label = y_label
        self.annotate = annotate
        self.legend = legend
        self.grid_value = grid_value
        self.origin_lines = origin_lines
        self.axis_ticks = axis_ticks
        self.anti_aliasing = anti_aliasing

        # PyQtGraph setup
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.plot_widget = pg.PlotWidget(title=self.title, background='k')
        self.layout.addWidget(self.plot_widget)

        self.plot_widget.showGrid(x=self.grid_value, y=self.grid_value)

        if not self.axis_ticks:
            self.plot_widget.getAxis('bottom').setTicks([])
            self.plot_widget.getAxis('left').setTicks([])

        if self.annotate:
            self.plot_widget.setLabel('left', self.y_label)
            self.plot_widget.setLabel('bottom', self.x_label)

        if self.origin_lines:
            self.plot_widget.addLine(x=0, pen=pg.mkPen('k', width=0.5))
            self.plot_widget.addLine(y=0, pen=pg.mkPen('k', width=0.5))

        if self.legend:
            self.plot_widget.addLegend()

        if self.anti_aliasing:
            self.plot_widget.setAntialiasing(True)

        self.lines = []
        self.straight_lines = []

        # Mouse interaction settings (for panning and zooming)
        self.plot_widget.setMouseEnabled(x=True, y=True)
        self.plot_widget.plotItem.vb.setLimits(xMin=None, xMax=None, yMin=None, yMax=None)

    def add_line(self, x_data, y_data, **kwargs):
        line = self.plot_widget.plot(x_data, y_data, **kwargs)
        self.lines.append(line)
        return line

    def remove_line(self, line):
        if line in self.lines:
            self.plot_widget.removeItem(line)
            self.lines.remove(line)

    def clear_lines(self):
        while self.lines:
            self.remove_line(self.lines[-1])
        while self.straight_lines:
            self.remove_line(self.straight_lines[-1])

    def add_straight_line(self, point, direction='V', **kwargs):
        if direction == 'V':
            straight_line = self.plot_widget.addLine(x=point, **kwargs)
        elif direction == 'H':
            straight_line = self.plot_widget.addLine(y=point, **kwargs)
        else:
            raise ValueError("Expected 'V' or 'H' for direction")
        self.straight_lines.append(straight_line)
        return straight_line

    def set_grid_value(self, grid_value: bool):
        self.grid_value = grid_value
        self.plot_widget.showGrid(x=self.grid_value, y=self.grid_value)

    def get_lines(self):
        return self.lines, self.straight_lines


q = queue.Queue()
cq = queue.Queue(maxsize=5)

stop_graph = threading.Event()  # threading event to signal the graph to close

def start_graph_thread():
    thread = threading.Thread(target=open_graph,)
    thread.daemon = True
    thread.start()
    return thread

def stop_graph_thread():
    stop_graph.set()

def open_graph(width=400, height=300):
    qt_app = QApplication(sys.argv)

    qt_graph = DynamicGraphWidget(title='Dynamic Graph Widget Example', legend=True, origin_lines=True)
    qt_graph.setWindowFlags(Qt.Widget)
    # set up the QT window

    q.put(qt_graph)

    qt_window = QMainWindow()
    qt_window.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint) #Qt.WindowStaysOnTopHint
    qt_window.setCentralWidget(qt_graph)
    qt_window.resize(width, height)
    qt_window.show()

    q.put(qt_window)
    hwnd = int(qt_window.winId())
    q.put(ctypes.windll.user32.GetAncestor(hwnd, 2))   # send window handle

    def check_stop():
        if stop_graph.is_set():
            qt_app.quit()

    def check_command_queue():
        if cq.qsize() > 0:
            q_item = cq.get_nowait()
            if q_item:
                print(q_item['method'], q_item['args'])
                q_item['method'](*q_item['args'])

    timer = QTimer()
    timer.timeout.connect(check_stop)
    timer.timeout.connect(check_command_queue)
    timer.start(1)


    qt_app.exec_()

def main():

    width = 400
    height = 300

    root = tk.Tk()
    root.geometry(f'{width}x{height}')

    frame = tk.Frame(root, width=400, height=300)
    frame.pack_propagate(False)
    frame.pack(expand=True, fill='both')
    root.update_idletasks()

    # start graph
    gt = start_graph_thread()

    graph = q.get()
    window = q.get()
    qt_hwnd = q.get()
    tk_hwnd = root.winfo_id()

    test_x = np.linspace(0, 6.28, 8192)
    test_y = np.sin(10 * test_x) * np.exp(-1 * test_x)

    graph.add_line(test_x, test_y, pen=pg.mkPen('g', width=2), name='sine')

    print(graph)

    last_x, last_y = [frame.winfo_rootx()], [frame.winfo_rooty()]
    dist_x, dist_y = [0], [0]
    w, h = [root.winfo_width()], [root.winfo_height()]

    def on_move(event):
        frame.update_idletasks()

        x = frame.winfo_rootx()
        y = frame.winfo_rooty()
        new_w = frame.winfo_width()
        new_h = frame.winfo_height()
        dist_x[0] = x - last_x[0]
        dist_y[0] = y - last_y[0]

        if abs(dist_x[0]) > 0 or abs(dist_y[0]) > 0:
            try:
                cq.put_nowait({'method': window.move, 'args': [x, y]})
            except (queue.Full, Exception) as e:
                print(f"issue sending move command to embedded window{e}")

        if w[0] != new_w or h[0] != new_h:
            try:
                cq.put_nowait({'method': window.resize, 'args': [new_w, new_h]})
            except (queue.Full, Exception) as e:
                print(f"issue sending resize command to embedded window{e}")

        print(f"Window moved to: ({x}, {y}), distance: ({x - last_x[0]}, {y - last_y[0]}), w x h: ({w}x{h})")
        last_x[0] = x
        last_y[0] = y

    def on_minimize(*args):
        try:
            cq.put_nowait({'method': window.hide, 'args': []})
        except (queue.Full, Exception) as e:
            print(f"issue sending resize command to embedded window{e}")

    def on_restore(*args):
        try:
            cq.put_nowait({'method': window.show, 'args': []})
        except (queue.Full, Exception) as e:
            print(f"issue sending resize command to embedded window{e}")

    def bring_qt_window_to_top():
        hwnd = wintypes.HWND(qt_hwnd)
        ctypes.windll.user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001)  # Bring Qt window to top

    def lower_qt_window():
        hwnd = wintypes.HWND(qt_hwnd)
        ctypes.windll.user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, 0x0001)  # Lower Qt window in z-order

    def keep_above_tk():
        qt_hwnd_win = wintypes.HWND(qt_hwnd)
        tk_hwnd_win = wintypes.HWND(tk_hwnd)

        # Move the Qt window to be just above the Tkinter window in the z-order
        ctypes.windll.user32.SetWindowPos(qt_hwnd_win, tk_hwnd_win, 0, 0, 0, 0,
                                          0x0001 | 0x0002 | 0x0004 | 0x0010)  # SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE



    # Bind the <Configure> event to the on_move function
    root.bind("<Configure>", on_move)
    root.bind("<Unmap>", on_minimize)
    root.bind("<Map>", on_restore)
    #root.bind("<FocusIn>", on_focus_in)
    #root.bind("<FocusOut>", on_focus_out)

    #root.after(1, keep_above_tk)

    # test_x = np.linspace(0, 6.28, 8192)
    # test_y = np.sin(10 * test_x) * np.exp(-1 * test_x)
    #
    # graph.add_line(test_x, test_y, pen=pg.mkPen('g', width=2), name='sine')
    # graph.add_line(test_x, -1 * test_y, pen=pg.mkPen('r', width=2, style=pg.QtCore.Qt.DashLine), name='inverted')
    # graph.add_line([1, 1], [-1, 1], pen=pg.mkPen('r', width=2, alpha=0.8), name='vert1')
    # graph.add_line([3, 3], [-1, 1], pen=pg.mkPen('r', width=10, alpha=0.3), name='vert2')
    # #graph.add_line([0, 6.28], [-1, 1], pen=pg.mkPen('y', width=30, alpha=0.2), name='diag')
    #
    # graph.add_straight_line(3.9, 'V', pen=pg.mkPen('purple', width=2, alpha=0.5))
    # graph.add_straight_line(0.5, 'H', pen=pg.mkPen('green', width=2, alpha=0.5))
    root.mainloop()


if __name__ == "__main__":
    main()