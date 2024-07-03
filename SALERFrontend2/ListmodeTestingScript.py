

# Benjamin Waters | CSM SALER Research | 7/2/2024

from TimestampPrint import timestamped_print, init_timestamp
import argparse
import time
import PipeManager2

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
        time.sleep(1)   # todo add these to senders directly if neccesary / fix callback race condition
        response = pipes.start_system_task_command()
        time.sleep(1)

        if response.xia_status != 0 or response.other_err != 0:
            timestamped_print("<main>: There was an issue starting the system>")
            exit(1)
        timestamped_print("<main>: system initialized successfully")

        pipes.set_parameter_value_task(0, "PULSERENA", 1)  # disable/enable pulser
        pipes.set_parameter_value_task(0, "AMRELAY", 1)
        pipes.adjust_offset_task_command(0, 512)
        pipes.set_acquisition_value_task_command(0, "trace_trigger_position", 32)

    else:
        timestamped_print("<main>: system was not initialized from command line")

    # set these acquisition values before starting the run

    # "mapping_mode"
    # "list_mode_variant"
    # "num_map_pixels"
    # "num_map_pixels_per_buffer"

    for i in range(4):
        pipes.set_acquisition_value_task_command(detChan=i*32, name="mapping_mode", value=3.0)
        pipes.set_acquisition_value_task_command(detChan=i * 32, name="list_mode_variant", value=8.0)
        pipes.set_acquisition_value_task_command(detChan=i * 32, name="num_map_pixels", value=0)
        pipes.set_acquisition_value_task_command(detChan=i * 32, name="num_map_pixels_per_buffer", value=-1)

    pipes.listmode_start_task_command(mode=1)

    time.sleep(1)

    pipes.test_task_command(user_string="Queue Still Working 1")

    pipes.listmode_stop_task_command()

    pipes.test_task_command(user_string="Queue Still Working 2")


    # try:
    #     while True:
    #         time.sleep(1)
    # except KeyboardInterrupt:
    #     pipes.close()
    #     timestamped_print("Main program terminated")