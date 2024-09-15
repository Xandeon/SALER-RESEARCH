
# Benjamin Waters | CSM SALER Research | 6/19/2024

# New Pipe Manager Class 2.0

import os
import time
import threading
import queue
from threading import Event
import re
import commands_pb2
from utils.TimestampPrint import timestamped_print, init_timestamp
from dataclasses import dataclass
from typing import List, Tuple, Any
from tkinter import filedialog

# generic error handler
def ValidateResponse(resp, caller: str):
    flag = False
    err_type = []
    if resp is not None:
        if resp.other_err != 0:
            timestamped_print(f"{caller} -> backend: other error: code = {resp.other_err}")
            flag = True
            err_type.append("Other backend error")
        elif resp.xia_status != 0:
            timestamped_print(f"{caller} -> backend: xia error: status = {resp.xia_status}")
            flag = True
            err_type.append(f"Backend XIA error: {resp.xia_status}")
    else:
        timestamped_print(f"{caller} -> backend returned no response")
        flag = True
        err_type.append("Backend returned no response")

    return flag, err_type


# --------------------------------------------- Callback system ---------------------------------------
# these are not really supposed to be used publicly

# Global task ID counter
task_id_counter = 0

def get_next_task_id():
    global task_id_counter
    task_id_counter += 1
    return task_id_counter

def sanitize_string(input_string: str) -> str:
    unsafe_characters = re.compile(r'[\r\n\t]')
    sanitized_string = unsafe_characters.sub('', input_string)
    sanitized_string = ''.join(ch for ch in sanitized_string if ch.isprintable())
    return sanitized_string

def wait_for_response(callback_event: Event, response_holder: dict, timeout=None):
    callback_event.wait()
    return response_holder["response"]

# -------- Class def

class PipeManager():
    def __init__(self, read_pipe_name, write_pipe_name):
        self.read_pipe_name = read_pipe_name
        self.write_pipe_name = write_pipe_name
        self.read_handle = None
        self.write_handle = None
        self.buffer_length = 4096  # IMPORTANT must be same as in C
        self.connected = False
        self.write_queue = queue.Queue()
        self.callbacks = {}
        self._open_pipes()

        self.read_thread = threading.Thread(target=self._read_from_pipe)
        self.write_thread = threading.Thread(target=self._write_to_pipe)
        self.read_thread.daemon = True
        self.write_thread.daemon = True
        self.read_thread.start()
        self.write_thread.start()

        self.response_handlers = {
            "test_task_response": self.handle_test_task_response,
            "init_handel_task_response": self.handle_init_handel_task_response,
            "start_system_task_response": self.handle_start_system_task_response,
            "get_acquisition_value_task_response": self.handle_get_acquisition_value_task_response,
            "set_acquisition_value_task_response": self.handle_set_acquisition_value_task_response,
            "get_parameter_value_task_response": self.handle_get_parameter_value_response,
            "set_parameter_value_task_response": self.handle_set_parameter_value_response,
            "adjust_offset_task_response": self.handle_adjust_offset_task_response,
            "trace_task_response": self.handle_trace_task_response,
            "listmode_start_task_response": self.handle_listmode_start_task_response,
            "listmode_stop_task_response": self.handle_listmode_stop_task_response,
            "analog_gain_calibrate_task_response": self.handle_analog_gain_calibrate_task_response,
            "disable_channel_task_response": self.handle_disable_channel_task_response,
            "bias_scan_task_response": self.handle_bias_scan_task_response,
            "save_system_task_response": self.handle_save_system_task_response,
            "memory_error_response": self.handle_memory_error_response,
        }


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
            command, command_id, callback_event, response_holder = self.write_queue.get()
            if self.connected:
                try:
                    os.write(self.write_handle, command)
                    os.fsync(self.write_handle)
                    timestamped_print(f"Sent command: {command.hex()}")
                    self.callbacks[command_id] = (callback_event, response_holder)  # Store the callback with the command ID
                except Exception as e:
                    timestamped_print(f"Error writing to pipe: {e}")
                    self.connected = False
                    # trigger callback event error
                    response_holder["response"] = f"Error: {str(e)}"
                    if callback_event:
                        callback_event.set()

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
                        if len(response) > 512:
                            timestamped_print("HEX string is greater than 512 bytes")
                        else:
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
                self.try_reconnect()

                # if the reconnection is successful send back an empty response
                if not self.connected:
                    # Trigger all pending callbacks with a timeout or connection failure message
                    for command_id, (callback_event, response_holder) in self.callbacks.items():
                        response_holder["response"] = "Error: Connection lost and reconnection failed."
                        if callback_event:
                            callback_event.set()
                    self.callbacks.clear()

    def _handle_response(self, response):
        try:
            parsed_response = commands_pb2.Response()
            parsed_response.ParseFromString(response)
            response_type = parsed_response.WhichOneof('response')
            if response_type is not None:
                handler = self.response_handlers.get(response_type)
                if handler:
                    result = handler(parsed_response)
                    callback_event, response_holder = self.callbacks.pop(parsed_response.id, (None, None))
                    if callback_event and response_holder is not None:
                        response_holder["response"] = result
                        callback_event.set()  # Set the event to unblock the waiting thread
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

    def send_command(self, command: bytes, command_id: int, timeout=None):
        callback_event = Event()
        response_holder = {}
        self.write_queue.put((command, command_id, callback_event, response_holder))
        return wait_for_response(callback_event, response_holder, timeout=timeout)

    # -------------------------------------------- commands senders ------------------------------------------------

    def test_task_command(self, user_string: str):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.test_task.user_string = sanitize_string(user_string)
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def init_handel_task_command(self, file_path: str, ask_ini=False):
        if ask_ini: # overrides the file_path provided, does no checks
            file_path = filedialog.askopenfilename(title="Please Select Configuration File",
                                                   filetypes=(("ini files", "*.ini"), ("All files", "*.*")))

        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.init_handel_task.filePath = sanitize_string(file_path)
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def start_system_task_command(self):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.start_system_task.SetInParent()
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def get_acquisition_value_task_command(self, detChan: int, name: str):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.get_acquisition_value_task.detChan = detChan
        command.get_acquisition_value_task.name = sanitize_string(name)
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def set_acquisition_value_task_command(self, detChan: int, name: str, value: float):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.set_acquisition_value_task.detChan = detChan
        command.set_acquisition_value_task.name = sanitize_string(name)
        command.set_acquisition_value_task.value = value
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def get_parameter_value_task(self, detChan: int, name: str):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.get_parameter_value_task.detChan = detChan
        command.get_parameter_value_task.name = sanitize_string(name)
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def set_parameter_value_task(self, detChan: int, name: str, value):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.set_parameter_value_task.detChan = detChan
        command.set_parameter_value_task.name = sanitize_string(name)
        command.set_parameter_value_task.value = value
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def adjust_offset_task_command(self, detChan: int, offset: float):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.adjust_offset_task.detChan = detChan
        command.adjust_offset_task.offset = offset
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def trace_task_command(self, detChan: int, sampling_interval: int):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.trace_task.detChan = detChan
        command.trace_task.sampling_interval = sampling_interval
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id, timeout=3)

    def listmode_start_task_command(self, mode: int, num_modules: int, folder_path: str):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.listmode_start_task.mode = mode
        command.listmode_start_task.num_modules = num_modules
        command.listmode_start_task.folder_path = folder_path
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def listmode_stop_task_command(self) -> bytes:
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.listmode_stop_task.SetInParent()
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def analog_gain_calibrate_task_command(self, detChan: int, scale_factor: float):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.analog_gain_calibrate_task.detChan = detChan
        command.analog_gain_calibrate_task.scale_factor = scale_factor
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def disable_channel_task_command(self, detChan: int):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.disable_channel_task.detChan = detChan
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def bias_scan_task_command(self, detChan: int):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.bias_scan_task.detChan = detChan
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    def save_system_task_command(self, file_path: str):
        command = commands_pb2.Command()
        command.id = get_next_task_id()
        command.save_system_task.filePath = sanitize_string(file_path)
        serialized_command = command.SerializeToString()
        return self.send_command(serialized_command, command.id)

    # ------------------------------------------------- Response Handlers --------------------------------------------

    def handle_test_task_response(self, response):
        details = response.test_task_response
        timestamped_print(f"Response id: {response.id}: TestTaskResponse: {details.response_string}")
        return TestTaskResponse(details.response_string)

    def handle_init_handel_task_response(self, response):
        details = response.init_handel_task_response
        timestamped_print(
            f"Response id: {response.id}: InitHandelTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
        return InitHandelTaskResponse(details.xia_status, details.other_err)

    def handle_start_system_task_response(self, response):
        details = response.start_system_task_response
        timestamped_print(
            f"Response id: {response.id}: StartSystemTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
        return StartSystemTaskResponse(details.xia_status, details.other_err)

    def handle_get_acquisition_value_task_response(self, response):
        details = response.get_acquisition_value_task_response
        timestamped_print(
            f"Response id: {response.id}: GetAcquisitionValueTaskResponse: return_value={details.return_value}, xia_status={details.xia_status}, other_err={details.other_err}")
        return GetAcquisitionValueTaskResponse(details.xia_status, details.other_err, details.return_value)

    def handle_set_acquisition_value_task_response(self, response):
        details = response.set_acquisition_value_task_response
        timestamped_print(
            f"Response id: {response.id}: SetAcquisitionValueTaskResponse: return_value={details.return_value}, xia_status={details.xia_status}, other_err={details.other_err}")
        return SetAcquisitionValueTaskResponse(details.xia_status, details.other_err, details.return_value)

    def handle_get_parameter_value_response(self, response):
        details = response.get_parameter_value_task_response
        timestamped_print(
            f"Response id: {response.id}: GetParameterValueTaskResponse: return_value={details.return_value}, xia_status={details.xia_status}, other_err={details.other_err}")
        return GetParameterValueTaskResponse(details.xia_status, details.other_err, details.return_value)

    def handle_set_parameter_value_response(self, response):
        details = response.set_parameter_value_task_response
        timestamped_print(
            f"Response id: {response.id}: SetParameterValueTaskResponse: return_value={details.return_value}, xia_status={details.xia_status}, other_err={details.other_err}")
        return SetParameterValueTaskResponse(details.xia_status, details.other_err, details.return_value)

    def handle_adjust_offset_task_response(self, response):
        details = response.adjust_offset_task_response
        timestamped_print(
            f"Response id: {response.id}: AdjustOffsetTaskResponse: xia_status: {details.xia_status}, other_err: {details.other_err}")
        return AdjustOffsetTaskResponse(details.xia_status, details.other_err)

    def handle_trace_task_response(self, response):
        details = response.trace_task_response
        timestamped_print(
            f"Response id: {response.id}: TraceTaskResponse: num_channels: {details.num_channels}, trace_length: {details.trace_length}, elapsed_time: {details.elapsed_time}, timestamp: {details.timestamp}, xia_status: {details.xia_status}, other_err={details.other_err}")
        traces = [trace.trace_data for trace in details.trace]
        return TraceTaskResponse(details.num_channels, details.trace_length, details.elapsed_time, details.timestamp,
                                 traces, details.xia_status, details.other_err)

    def handle_listmode_start_task_response(self, response):
        details = response.listmode_start_task_response
        timestamped_print(
            f"Response id: {response.id}: ListmodeStartTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}"
        )
        return ListmodeStartTaskResponse(details.xia_status, details.other_err)

    def handle_listmode_stop_task_response(self, response):
        details = response.listmode_stop_task_response
        timestamped_print(
            f"Response id: {response.id}: ListmodeStopTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}"
        )
        return ListmodeStopTaskResponse(details.xia_status, details.other_err)

    def handle_analog_gain_calibrate_task_response(self, response):
        details = response.analog_gain_calibrate_task_response
        timestamped_print(
            f"Response id: {response.id}: AnalogGainCalibrateTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}"
        )
        return AnalogGainCalibrateTaskResponse(details.xia_status, details.other_err)

    def handle_disable_channel_task_response(self, response):
        details = response.disable_channel_task_response
        timestamped_print(
            f"Response id: {response.id}: DisableChannelTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
        return DisableChannelTaskResponse(details.xia_status, details.other_err)

    def handle_bias_scan_task_response(self, response):
        details = response.bias_scan_task_response
        timestamped_print(
            f"Response id: {response.id}: BiasScanTaskResponse: num_channels: {details.num_channels}, scan_length: {details.scan_length}, noise_length: {details.noise_length}, timestamp: {details.timestamp}, xia_status: {details.xia_status}, other_err={details.other_err}")
        scans = [scan.scan_data for scan in details.scans]
        noise = [noise.noise_data for noise in details.noise]
        return BiasScanTaskResponse(details.num_channels, details.scan_length, details.noise_length, details.timestamp,
                                    scans, noise, details.xia_status, details.other_err)

    def handle_save_system_task_response(self, response):
        details = response.save_system_task_response
        timestamped_print(
            f"Response id: {response.id}: SaveSystemTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
        return SaveSystemTaskResponse(details.xia_status, details.other_err)

    def handle_memory_error_response(self, response):
        # Assuming response contains just the id, since MemoryErrorResponse has no fields
        timestamped_print(f"Response id: {response.id}: MemoryErrorResponse: There was a memory allocation error in the backend")
        return MemoryErrorResponse()



# -------------------------------------------------- Response Data Classes --------------------------------------------
# todo add field descriptors

@dataclass
class TestTaskResponse:
    response_string: str
    xia_status: int = 0
    other_err: int = 0

@dataclass
class InitHandelTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class StartSystemTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class GetAcquisitionValueTaskResponse:
    xia_status: int
    other_err: int
    return_value: Any

@dataclass
class SetAcquisitionValueTaskResponse:
    xia_status: int
    other_err: int
    return_value: Any

@dataclass
class GetParameterValueTaskResponse:
    xia_status: int
    other_err: int
    return_value: Any

@dataclass
class SetParameterValueTaskResponse:
    xia_status: int
    other_err: int
    return_value: Any

@dataclass
class AdjustOffsetTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class TraceTaskResponse:
    num_channels: int
    trace_length: int
    elapsed_time: float
    timestamp: float
    traces: List[List[int]]
    xia_status: int
    other_err: int

@dataclass
class ListmodeStartTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class ListmodeStopTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class AnalogGainCalibrateTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class DisableChannelTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class BiasScanTaskResponse:
    num_channels: int
    scan_length: int
    noise_length: int
    timestamp: str
    scans: List[List[int]]
    noise: List[List[int]]
    xia_status: int
    other_err: int

@dataclass
class SaveSystemTaskResponse:
    xia_status: int
    other_err: int

@dataclass
class MemoryErrorResponse:
    xia_status: int = 0
    other_err: int = 1


def old_main():
    # Example usage of commands
    response = pipes.test_task_command("BRUHHHHH")
    print("Test task response:", response)

    response = pipes.init_handel_task_command("ffs2.ini")
    print("Init Handel task response:", response)

    response = pipes.start_system_task_command()
    print("Start system task response:", response)

    response = pipes.get_acquisition_value_task_command(detChan=0, name="trace_trigger_position")
    print("Get acquisition value task response:", response)

    response = pipes.set_acquisition_value_task_command(detChan=0, name="trace_trigger_position", value=60)
    print("Set acquisition value task response:", response)

    response = pipes.get_acquisition_value_task_command(detChan=0, name="trace_trigger_position")
    print("Get acquisition value task response:", response)

    response = pipes.get_parameter_value_task(detChan=0, name="TRACELEN")
    print("Get parameter value task response:", response)

    response = pipes.set_parameter_value_task(detChan=0, name="TRACELEN", value=128)
    print("Set parameter value task response:", response)

    response = pipes.get_parameter_value_task(detChan=0, name="TRACELEN")
    print("Get parameter value task response:", response)

    response = pipes.adjust_offset_task_command(detChan=0, offset=512)
    print("Adjust offset task response:", response)

    response = pipes.trace_task_command(sampling_interval=20)
    print("Trace task response:", response)
    print("Number of channels:", response.num_channels)
    print("Trace length:", response.trace_length)


if __name__ == "__main__":
    READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
    WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

    init_timestamp(1, 0)

    pipes = PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    timestamped_print("Testing in: ")
    for i in range(3, 0, -1):
        time.sleep(0.5)
        timestamped_print(f"{i}")

    pipes.init_handel_task_command(file_path="", ask_ini=True)

    pipes.start_system_task_command()

    time.sleep(1)

    pipes.get_acquisition_value_task_command(detChan=0, name="trace_trigger_position")

    time.sleep(1)

    pipes.get_acquisition_value_task_command(detChan=0, name="trace_trigger_position")

    # Keep the main thread running to allow continuous operation of the read/write threads
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pipes.close()
        timestamped_print("Main program terminated")

