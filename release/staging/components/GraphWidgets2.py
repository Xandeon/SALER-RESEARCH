# PyQT5 Reimplementation (should have put massive ridiculous insanity) | Ben Waters | 8/16/2024

"""
future ben do this:

app = QtGui.QApplication.instance()

# Pause the entire event loop (freezes the GUI)
app.processEvents()  # Update any pending events
app.quit()  # This effectively "pauses" everything

# Later, to resume (relaunch the event loop)
app.exec_()

"""

import queue
import sys
import time

from components.MenuBar3 import *

import numpy as np
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel
import pyqtgraph as pg
from PyQt5.QtCore import Qt, QTimer

import win32gui
import win32con

import threading
import tkinter as tk


def enum_windows_proc(hwnd, windows):
    """
    Returns: list of visible window handles
    """
    if win32gui.IsWindowVisible(hwnd):
        windows.append(hwnd)
    return True


def get_windows_z_order() -> list[tuple[any, any]]:
    """
    Gets list of windows in current z-order

    Returns:
         list[tuple(int, string)]: enumerable list of window handles and titles
    """
    windows = []
    win32gui.EnumWindows(enum_windows_proc, windows)
    windows_z_order = [(hwnd, win32gui.GetWindowText(hwnd)) for hwnd in windows]
    return windows_z_order


def set_window_z_order(target_hwnd, move_hwnd):
    """
    Sets the window corresponding to move_hwnd to the position behind the target_hwnd window

    Args:
        target_hwnd (int): Handle of the top window
        move_hwnd (int): Handle of the window to be moved below the top window

    Returns:
         bool: True if the window was moved correctly or was already in the right spot
    """
    # Get the current Z-order
    windows_z_order = get_windows_z_order()

    # Find the position of the target window in the Z-order
    target_index = None
    move_index = None
    for i, (hwnd, title) in enumerate(windows_z_order):
        if hwnd == target_hwnd:
            target_index = i
        if hwnd == move_hwnd:
            move_index = i
        if target_index is not None and move_index is not None:
            break

    # Check if both target and move windows were found
    if target_index is None:
        # print("Target window handle not found in Z-order.")
        return False
    if move_index is None:
        # print("Move window handle not found in Z-order.")
        return False

    # Check if the move_hwnd is already right behind the target_hwnd
    if move_index == target_index - 1:
        return True

    # Get the handle of the window right after the target
    if target_index == 0:
        after_hwnd = 0  # Move the window to the bottom-most position (Z-order)
    else:
        after_hwnd = windows_z_order[target_index - 1][0]

    # move the window behind the target
    try:
        win32gui.SetWindowPos(
            move_hwnd,
            after_hwnd,
            0, 0, 0, 0,
            win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE
        )
    except Exception as e:
        print(f"Error: {e}")
    return True


class DynamicGraphWidget(QWidget):
    def __init__(self, parent=None, title='Graph', x_label="x-axis", y_label="y-axis",
                 annotate=True,
                 grid_value=True,
                 legend=False,
                 origin_lines=False,
                 axis_ticks=True,
                 anti_aliasing=False,
                 mouse_tracker=True,
                 follow_mouse=True):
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
        self.mouse_tracker = mouse_tracker
        self.follow_mouse = follow_mouse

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

        # Mouse interaction settings (for panning and zooming)
        self.plot_widget.setMouseEnabled(x=True, y=True)
        self.plot_widget.plotItem.vb.setLimits(xMin=None, xMax=None, yMin=None, yMax=None)

        # label to display mouse position
        self.mouse_position_label = QLabel(self)
        self.mouse_position_label.setStyleSheet("QLabel { background-color : rgba(0, 0, 0, 50%); color : white; }")
        # self.mouse_position_label.setFixedSize(100, 20)
        self.mouse_position_label.move(10, 10)  # Initial position of the label
        self.mouse_position_label.hide()

        # Enable mouse tracking
        self.plot_widget.setMouseTracking(True)

        # Connect the mouse move event to update the label
        self.plot_widget.scene().sigMouseMoved.connect(self.onMouseMoved)

        # Timer to hide label when mouse leaves plot area
        self.hide_label_timer = QTimer()
        self.hide_label_timer.setInterval(100)  # Check every 100ms
        self.hide_label_timer.timeout.connect(self.check_mouse_leave)
        self.hide_label_timer.start()

    def set_mouse_tracker(self, setting: bool):
        self.mouse_tracker = setting
        self.mouse_position_label.hide()

    # event that sets the mouse tracker text
    def onMouseMoved(self, evt):
        if self.mouse_tracker:
            # Get the mouse position in scene coordinates and map to the label
            mouse_point = self.plot_widget.plotItem.vb.mapSceneToView(evt)
            self.mouse_position_label.setText(f"x={mouse_point.x():.2f}, y={mouse_point.y():.2f}")
            self.mouse_position_label.adjustSize()

            if self.follow_mouse:
                pos = self.plot_widget.plotItem.vb.mapViewToScene(mouse_point)
                self.mouse_position_label.move(int(pos.x()), int(pos.y()) - 20)

    def check_mouse_leave(self):
        # Get current mouse position relative to the plot widget
        cursor_pos = self.plot_widget.mapFromGlobal(self.cursor().pos())
        rect = self.plot_widget.viewport().rect()

        # If the mouse is outside the plot area, hide the label
        if not rect.contains(cursor_pos):
            self.mouse_position_label.hide()
        else:
            self.mouse_position_label.show()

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

    def set_grid_value(self, grid_value: bool):
        self.grid_value = grid_value
        self.plot_widget.showGrid(x=self.grid_value, y=self.grid_value)

    def get_lines(self):
        return self.lines


class GraphFrame(tk.Frame):

    def __init__(self, master, width=400, height=300, **kwargs):
        super().__init__(master, width=width, height=height, bg='#111111', **kwargs)
        self.pack_propagate(False)

        self.master = master

        self.q = queue.Queue()
        self.cq = queue.Queue()

        self.winfo_toplevel().update_idletasks()
        self.tk_hwnd = win32gui.FindWindow(None, self.winfo_toplevel().title())
        self.last_click_x = 0
        self.last_click_y = 0
        self.last_frame_root_x = self.winfo_rootx()
        self.last_frame_root_y = self.winfo_rooty()
        self.last_frame_width = width
        self.last_frame_height = height

        self.stop_graph = threading.Event()
        self.q_window = None
        self.graph_thread = self._start_graph_thread()  # populates q_window with a class
        self.graph_handle = self.q.get()
        self.window_handle = self.q.get()

        self.configure_bind_id = self.winfo_toplevel().bind("<Configure>", self._on_move)
        self.focus_in_bind_id = self.winfo_toplevel().bind("<FocusIn>", self._sync_z_order)
        self.focus_out_bind_id = self.winfo_toplevel().bind("<FocusOut>", self._sync_z_order)
        self.unmap_bind_id = self.winfo_toplevel().bind("<Unmap>", self._on_minimize)
        self.map_bind_id = self.winfo_toplevel().bind("<Map>", self._on_restore)

        self.winfo_toplevel().wm_attributes("-transparentcolor", "#111111") # make the frame transparent

    def destroy(self) -> None:
        self._stop_graph_thread()
        self.graph_thread.join()

        top_level = self.winfo_toplevel()
        top_level.unbind("<Configure>", self.configure_bind_id)
        top_level.unbind("<FocusIn>", self.focus_in_bind_id)
        top_level.unbind("<FocusOut>", self.focus_out_bind_id)
        top_level.unbind("<Unmap>", self.unmap_bind_id)
        top_level.unbind("<Map>", self.map_bind_id)

        self.winfo_toplevel().wm_attributes("-transparentcolor", "") # reset transparent color

        super().destroy()

    # events

    def _sync_z_order(self, event):
        self.qt_hwnd = int(self.window_handle.winId())
        set_window_z_order(self.tk_hwnd, self.qt_hwnd)

    def _on_mouse_enter(self, event):
        print("mouse is in tk region")

    def _on_mouse_leave(self, event):
        print("mouse is out of tk region")

    def _on_move(self, event):
        self.update_idletasks()

        x = self.winfo_rootx()
        y = self.winfo_rooty()
        new_w = self.winfo_width()
        new_h = self.winfo_height()
        dist_x = x - self.last_frame_root_x
        dist_y = y - self.last_frame_root_y

        if abs(dist_x) > 0 or abs(dist_y) > 0:
            try:
                self.cq.put_nowait({'method': self.window_handle.move, 'args': [x, y], 'kwargs': {}})
            except (queue.Full, Exception) as e:
                print(f"issue sending move command to embedded window {e}")

        if self.last_frame_width != new_w or self.last_frame_height != new_h:
            try:
                self.cq.put_nowait({'method': self.window_handle.resize, 'args': [new_w, new_h], 'kwargs': {}})
            except (queue.Full, Exception) as e:
                print(f"issue sending resize command to embedded window {e}")

        # print(f"tk frame moved to: ({x}, {y}), distance: ({dist_x}, {dist_y}), w x h: ({new_w}x{new_h})")
        self.last_frame_root_x = x
        self.last_frame_root_y = y
        self.last_frame_width = new_w
        self.last_frame_height = new_h

    def _on_minimize(self, event):
        try:
            self.cq.put_nowait({'method': self.window_handle.hide, 'args': [], 'kwargs': {}})
        except (queue.Full, Exception) as e:
            print(f"issue sending hide command to embedded window{e}")
        self._sync_z_order(None)

    def _on_restore(self, event):
        try:
            self.cq.put_nowait({'method': self.window_handle.show, 'args': [], 'kwargs': {}})
        except (queue.Full, Exception) as e:
            print(f"issue sending show command to embedded window{e}")
        self._sync_z_order(None)

    # Thread handling

    def _stop_graph_thread(self):
        self.stop_graph.set()

    def _start_graph_thread(self):
        thread = threading.Thread(target=self._open_graph, args=[])
        thread.daemon = True
        thread.start()
        print("Graph thread started")
        return thread

    def _open_graph(self):
        qt_app = QApplication(sys.argv)
        qt_app.setApplicationName("qt_graph")
        self.q_window = self.QtGraphWindow(self.cq, self.q, self.stop_graph, self.tk_hwnd)

        qt_app.exec_()

    class QtGraphWindow(QMainWindow):
        """
        Class intended to be spawned inside a thread, managed by GraphFrame. Calls to items in this class must be
        made via the inbound (queue) parameter. for example to move the window we would ideally run:

        >>QtGraphWindow_instance.qt_graph.move(new_x, new_y)

        Instead, we must do this through the queue by passing a formatted dictionary:

        >>queue = queue.Queue() *#this is passed to the __init__() call*

        ...

        >>dict = {'method': QtGraphWindow_instance.qt_graph,
                'args': [new_x, new_y],\n
                'kwargs': { *your kwargs here* }}\n

        >>queue.put(dict)
        """

        def __init__(self, inbound, outbound, stop_event: threading.Event, tk_hwnd: int, width=400, height=300):
            """
            :param inbound: queue for inbound commands
            :type inbound: queue.Queue
            :param outbound: queue
            :type outbound: queue.Queue
            :param stop_event: event for stopping the Qt thread
            :type: threading.Event
            :param tk_hwnd: the Tk window handle
            :param width: initial width in pixels
            :param height: initial height in pixels
            """
            super().__init__()
            self.inbound = inbound  # queue
            self.outbound = outbound  # queue
            self.stop_event = stop_event  # threading stop event
            self.tk_hwnd = tk_hwnd

            self.qt_graph = DynamicGraphWidget(title='Dynamic Graph Widget Example', legend=True, origin_lines=True,
                                               anti_aliasing=True)
            self.qt_graph.setWindowFlags(Qt.Widget)

            self.setWindowFlags(
                Qt.FramelessWindowHint | Qt.Tool)  # | Qt.WindowStaysOnTopHint | Qt.BypassWindowManagerHint
            self.setCentralWidget(self.qt_graph)
            self.resize(width, height)
            self.show()

            self.qt_hwnd = int(self.winId())  # get the window handle for qt
            print("tk_hwnd: ", self.tk_hwnd)
            print("qt_hwnd: ", self.qt_hwnd)

            self.outbound.put(self.qt_graph)  # send the handle for the graph class to the GraphFrame class
            self.outbound.put(self)  # send the handle for the window class to the GraphFrame class

            # fast timer
            self.timer = QTimer()
            self.timer.timeout.connect(self.check_stop)
            self.timer.timeout.connect(self.check_command_queue)
            self.timer.start(1)

        def check_stop(self):
            """
            - Should be run on a QTimer \n
            - checks if the thread stop event is set, Kills the Qt thread if so
            :return: none
            """
            if self.stop_event.is_set():
                QApplication.quit()

        def check_command_queue(self):
            """
            - Should be run on a fast QTImer \n
            - Checks for an item in the inbound queue, and runs the method that was queued
            :return: none
            """
            if self.inbound.qsize() > 0:
                q_item = self.inbound.get_nowait()
                if q_item:
                    # print(f"Graph Thread: ", q_item['method'], q_item['args'])

                    try:
                        q_item['method'](*q_item['args'], **q_item['kwargs'])  # runs the command
                    except Exception as e:
                        print(f"QTGraphWindow: exception occurred: {e}")

        def focusOutEvent(self, event) -> None:
            self.qt_hwnd = int(self.winId())  # get the window handle for qt
            set_window_z_order(self.tk_hwnd, self.qt_hwnd)

            super().focusOutEvent(event)

    # graph manipulation

    def clear_lines(self):
        com = {'method': self.graph_handle.clear_lines,
               'args': [],
               'kwargs': {}}
        try:
            self.cq.put_nowait(com)
        except (queue.Full, Exception) as e:
            print(f"graph_frame <add_line>: {e}")

    def add_line(self, x_data, y_data, **kwargs):
        com = {'method': self.graph_handle.add_line,
               'args': [x_data, y_data],
               'kwargs': kwargs}
        try:
            self.cq.put_nowait(com)
        except (queue.Full, Exception) as e:
            print(f"graph_frame <add_line>: {e}")

    def set_grid_value(self, setting: bool):
        com = {'method': self.graph_handle.set_grid_value,
               'args': [setting],
               'kwargs': {}}
        try:
            self.cq.put_nowait(com)
        except (queue.Full, Exception) as e:
            print(f"graph_frame <add_line>: {e}")

    def add_item(self, item):
        com = {'method': self.graph_handle.plot_widget.addItem,
               'args': [item],
               'kwargs': {}}
        try:
            self.cq.put_nowait(com)
        except (queue.Full, Exception) as e:
            print(f"graph_frame <add_line>: {e}")

    def set_x_range(self, min, max):
        com = {'method': self.graph_handle.plot_widget.setXRange,
               'args': [min, max],
               'kwargs': {}}
        try:
            self.cq.put_nowait(com)
        except (queue.Full, Exception) as e:
            print(f"graph_frame <add_line>: {e}")

class CustomInfiniteLine(pg.InfiniteLine):
    def __init__(self,
                 drag_command=None,  # must take a position value
                 drag_finish_command=None,  # must take a position value

                 **kwargs):
        super().__init__(**kwargs)
        self.drag_command = drag_command
        self.drag_finish_command = drag_finish_command

    def hoverEnterEvent(self, ev):
        super().hoverEnterEvent(ev)
        print("hover enter")

    def hoverLeaveEvent(self, event):
        super().hoverLeaveEvent(event)
        print("hover leave")

    def mouseDragEvent(self, event):
        super().mouseDragEvent(event)

        print(f"dragged : pos= {self.value()}")
        if self.drag_command is not None:
            self.drag_command(self.value())

        if event.isFinish():
            print(f"finished dragging at {self.value()}")
            if self.drag_finish_command is not None:
                self.drag_finish_command(self.value())


def main2():
    root = tk.Tk()
    root.geometry(f'400x400')

    # Make the Toplevel window transparent
    root.wm_attributes("-transparentcolor", "#111111")  # Make 'white' color transparent

    menu = MenuManager(root)
    menu.pack(side='top', anchor='nw')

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
    add_button(manage, text="Manage 3")
    add_button(manage, text="Manage 4")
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

    menu.draw_menus()

    gf = GraphFrame(root)
    gf.pack(expand=True, fill='both', padx=20, pady=20)

    test_x = np.linspace(0, 6.28, 8192)
    test_y = np.sin(10 * test_x) * np.exp(-1 * test_x)
    gf.graph_handle.add_line(test_x, test_y)

    # add movable infinite line
    line = pg.InfiniteLine(angle=90,
                           movable=True,
                           pen=pg.mkPen(color='r', width=2),
                           hoverPen=pg.mkPen(color='g', width=2),
                           bounds=[0, 6.28],
                           span=(-2000, 2000))
    gf.graph_handle.plot_widget.addItem(line)

    def move_line():
        for i in range(0, 628):
            time.sleep(0.01)
            value = i / 100
            line.setPos(value)

    def drag_done(pos):
        print(f"outside command, pose = {pos}")

    line2 = CustomInfiniteLine(drag_finish_command=drag_done,
                               angle=90,
                               movable=True,
                               pen=pg.mkPen(color='b', width=2),
                               hoverPen=pg.mkPen(color='y', width=2),
                               bounds=[0, 6.28],
                               span=(-2000, 2000))
    gf.graph_handle.plot_widget.addItem(line2)

    gf.graph_handle.set_mouse_tracker(True)

    def add_line_after():
        gf.add_line(test_x, test_y * 2, pen=pg.mkPen(color='red'))

    root.after(2000, add_line_after)

    winds = get_windows_z_order()

    for hwnd, name in winds:
        print(f"{hwnd}: {name}")

    # root.after(3000, gf.destroy)

    root.mainloop()


if __name__ == "__main__":
    main2()
