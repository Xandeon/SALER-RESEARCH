


from TimestampPrint import timestamped_print, init_timestamp
import PipeManager2
import argparse
import time
import tkinter as tk
import numpy as np
from GraphWidgets import DynamicGraphWidget


if __name__ == "__main__":

    READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
    WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

    init_timestamp(1, 0)

    pipes = PipeManager2.PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    parser = argparse.ArgumentParser(description='Provide a file path for the system task.')
    parser.add_argument('--file_path', type=str, help='The file path to the configuration file.')

    args = parser.parse_args()

    if args.file_path:
        pipes.init_handel_task_command(file_path=args.file_path)
        time.sleep(1)
        response = pipes.start_system_task_command()
        time.sleep(1)

        if response.xia_status != 0 or response.other_err != 0:
            timestamped_print("<main>: There was an issue starting the system>")
            exit(1)
        timestamped_print("<main>: system initialized successfully")

        pipes.set_parameter_value_task(0, "PULSERENA", 0)  # disable pulser
        pipes.set_parameter_value_task(0, "AMRELAY", 1)
        pipes.adjust_offset_task_command(0, 512)
        pipes.set_acquisition_value_task_command(0, "trace_trigger_position", 32)

    else:
        timestamped_print("<main>: system was not initialized from command line")



    card1 = pipes.trace_task_command(detChan=0, sampling_interval=20)
    card2 = pipes.trace_task_command(detChan=32, sampling_interval=20)
    card3 = pipes.trace_task_command(detChan=64, sampling_interval=20)
    card4 = pipes.trace_task_command(detChan=96, sampling_interval=20)
    domain = np.arange(1, len(card1.traces[0])+1)

    # little app setup
    root = tk.Tk()
    root.geometry("800x600")

    graph = DynamicGraphWidget(root)
    graph.pack(side="top", expand=True, fill='both')


    if len(card1.traces) > 0:
        graph.add_line(domain, card1.traces[0], color="red", alpha=0.7)

    if len(card2.traces) > 0:
        graph.add_line(domain, card2.traces[0], color="green", alpha=0.7)

    if len(card3.traces) > 0:
        graph.add_line(domain, card3.traces[0], color="blue", alpha=0.7)

    if len(card4.traces) > 0:
        graph.add_line(domain, card4.traces[0], color="magenta", alpha=0.7)

    graph.plot_update()

    root.mainloop()








