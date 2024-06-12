
# Benjamin Waters | CSM SALER Research | 5/30/2024 (Update that worked: 6/3/2024)

import os
import time
from TimestampPrint import timestamped_print

class PipeWrapper():
    def __init__(self, read_pipe_name, write_pipe_name):
        self.read_pipe_name = read_pipe_name
        self.write_pipe_name = write_pipe_name
        self.read_handle = None
        self.write_handle = None
        self.buffer_length = 4096
        self.connected = False
        self._open_pipes()

    def _open_pipes(self):
        try:
            self.read_handle = os.open(self.read_pipe_name, os.O_RDONLY)
            self.write_handle = os.open(self.write_pipe_name, os.O_WRONLY)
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

    def write(self, command: bytes):

        if command.__sizeof__() > self.buffer_length:
            timestamped_print("PipeWrapper.write: command is to long, shorten string")
            return

        if self.connected:
            try:
                os.write(self.write_handle, command)
                timestamped_print(f"Sent command: {command.hex()}")
            except Exception as e:
                timestamped_print(f"Error writing to pipe: {e}")
                self.connected = False
        else:
            timestamped_print("PipeWrapper.write: pipes have not been connected")

    def read(self) -> bytes:
        if self.connected:
            while self.connected:
                try:
                    response = os.read(self.read_handle, self.buffer_length)
                    if response:
                        return response
                    else:
                        timestamped_print("PipeWrapper.read: no data available, retrying...")
                        time.sleep(1)  # Sleep for a while before retrying
                except OSError as e:
                    if e.errno != 11:  # Resource temporarily unavailable
                        timestamped_print(f"Error reading from pipe: {e}")
                        self.connected = False
                        return b"Error: No response"
        else:
            timestamped_print("PipeWrapper.read: pipes have not been connected")
            return b"Error: Not connected"

    def close(self):
        if self.connected:
            os.close(self.read_handle)
            os.close(self.write_handle)
            self.connected = False
            timestamped_print("Pipe connections closed")
        else:
            timestamped_print("PipeWrapper.close: pipes have not been connected")

    def send_command(self, command: bytes):
        self.write(command)

    def receive_response(self) -> bytes:
        return self.read()
