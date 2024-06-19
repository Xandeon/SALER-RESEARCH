
# Benjamin Waters | CSM SALER Research | 6/11/2024

# New Pipe Manager Class

# Benjamin Waters | CSM SALER Research | 6/11/2024

# New Pipe Manager Class

from TimestampPrint import *

import os
import sys
import time
import threading
import queue
from TimestampPrint import timestamped_print, init_timestamp
from ipc_tables import response_handlers, command_handlers
import commands_pb2


class PipeManager():
    def __init__(self, read_pipe_name, write_pipe_name):
        self.read_pipe_name = read_pipe_name
        self.write_pipe_name = write_pipe_name
        self.read_handle = None
        self.write_handle = None
        self.buffer_length = 4096 # IMPORTAANT must be same as in C
        self.connected = False
        self.write_queue = queue.Queue()
        self._open_pipes()

        self.read_thread = threading.Thread(target=self._read_from_pipe)
        self.write_thread = threading.Thread(target=self._write_to_pipe)
        self.read_thread.daemon = True
        self.write_thread.daemon = True
        self.read_thread.start()
        self.write_thread.start()

    def _open_pipes(self):
        try:
            self.read_handle = os.open(self.read_pipe_name, os.O_RDONLY | os.O_BINARY)
            self.write_handle = os.open(self.write_pipe_name, os.O_WRONLY | os.O_BINARY)
            self.connected = True
            timestamped_print("Named pipes opened successfully")
        except Exception as e:
            timestamped_print(f"Error opening named pipes: {e}")
            self.connected = False

    def try_reconnect(self):
        if not self.connected:
            timestamped_print("Attempting to reconnect")
            self._open_pipes()
        else:
            timestamped_print("Pipes already connected")

    def _write_to_pipe(self):
        while True:
            command = self.write_queue.get() # change to change blocking time
            if self.connected:
                try:
                    os.write(self.write_handle, command)
                    os.fsync(self.write_handle)
                    timestamped_print(f"Sent command: {command.hex()}")
                except Exception as e:
                    timestamped_print(f"Error writing to pipe: {e}")
                    self.connected = False
            else:
                timestamped_print("PipeManager.write: pipes have not been connected")
            self.write_queue.task_done()

    def _read_from_pipe(self):
        while True:
            if self.connected:
                try:
                    response = os.read(self.read_handle, self.buffer_length)

                    # Continue reading if response length is evenly divisible by buffer_length (for chunked data)
                    while response and len(response) % self.buffer_length == 0:
                        additional_response = os.read(self.read_handle, self.buffer_length)
                        if additional_response:
                            response += additional_response
                        else:
                            break

                    if response:
                        timestamped_print(f"Response byte (hex) {response.hex()}")
                        timestamped_print(f"Response length (bytes) {len(response)}")
                        self._handle_response(response)
                    else:
                        time.sleep(1)  # Sleep for a while before retrying
                except OSError as e:
                    if e.errno != 11:  # Resource temporarily unavailable
                        timestamped_print(f"Error reading from pipe: {e}")
                        self.connected = False
            else:
                timestamped_print("PipeManager.read: pipes have not been connected")
                time.sleep(1)  # Sleep for a while before retrying

    def _handle_response(self, response):
        try:
            parsed_response = commands_pb2.Response()
            parsed_response.ParseFromString(response)
            response_type = parsed_response.WhichOneof('response')
            if response_type is not None:
                handler = response_handlers.get(response_type)
                if handler:
                    handler(parsed_response)
                else:
                    timestamped_print(f"No handler found for response type: {response_type}")
        except Exception as e:
            timestamped_print(f"Error handling response: {e}")

    def close(self):
        if self.connected:
            os.close(self.read_handle)
            os.close(self.write_handle)
            self.connected = False
            timestamped_print("Pipe connections closed")
        else:
            timestamped_print("PipeManager.close: pipes have not been connected")

    def send_command(self, command: bytes):
        self.write_queue.put(command)
        time.sleep(0.001)


if __name__ == "__main__":
    READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
    WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

    init_timestamp(1, 0)

    pipes = PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    command = command_handlers["test_task"]("BRUHHHHH")
    pipes.send_command(command)

    command = command_handlers["init_handel_task"]("ffs2.ini")
    pipes.send_command(command)

    command = command_handlers["start_system_task"]()
    pipes.send_command(command)

    command = command_handlers["get_acquisition_value_task"](detChan=0, name="trace_trigger_position")
    pipes.send_command(command)

    command = command_handlers["set_acquisition_value_task"](detChan=0, name="trace_trigger_position", value=60)
    pipes.send_command(command)

    command = command_handlers["get_acquisition_value_task"](detChan=0, name="trace_trigger_position")
    pipes.send_command(command)

    command = command_handlers["get_parameter_value_task"](detChan=0, name="TRACELEN")
    pipes.send_command(command)

    command = command_handlers["set_parameter_value_task"](detChan=0, name="TRACELEN", value=128)
    pipes.send_command(command)

    command = command_handlers["get_parameter_value_task"](detChan=0, name="TRACELEN")
    pipes.send_command(command)

    command = command_handlers["adjust_offset_task"](detChan=0, offset=512)
    pipes.send_command(command)

    command = command_handlers["trace_task"](sampling_interval=20)
    pipes.send_command(command)

    # todo in MPX_32d_Engine (the main module) add wrappers for each of these

    # Keep the main thread running to allow continuous operation of the read/write threads
    # gui main loop will handle this
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pipes.close()
        timestamped_print("Main program terminated")







