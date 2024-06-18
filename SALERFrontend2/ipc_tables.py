

# Benjamin Waters | CSM SALER Research | 6/8/2024

import commands_pb2
import re
from TimestampPrint import *

# ---------------------------------------------- ID System ------------------------------------------------------

# Global task ID counter
task_id_counter = 0


def get_next_task_id():
    global task_id_counter
    task_id_counter += 1
    return task_id_counter

# ------------------------------------------- Command Handlers --------------------------------------------------


def test_task_command(user_string: str) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.test_task.user_string = sanitize_string(user_string)
    return command.SerializeToString()

def init_handel_task_command(file_path: str) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.init_handel_task.filePath = sanitize_string(file_path)
    return command.SerializeToString()

def start_system_task_command() -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.start_system_task.SetInParent()
    return command.SerializeToString()

def get_acquisition_value_task_command(detChan: int, name: str) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.get_acquisition_value_task.detChan = detChan
    command.get_acquisition_value_task.name = sanitize_string(name)   #todo, add validation here??
    return command.SerializeToString()


def set_acquisition_value_task_command(detChan: int, name: str, value: float) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.set_acquisition_value_task.detChan = detChan
    command.set_acquisition_value_task.name = sanitize_string(name)   #todo, add validation here??
    command.set_acquisition_value_task.value = value
    return command.SerializeToString()


def get_parameter_value_task(detChan: int, name: str) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.get_parameter_value_task.detChan = detChan
    command.get_parameter_value_task.name = sanitize_string(name)
    return command.SerializeToString()


def set_parameter_value_task(detChan: int, name: str, value) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.set_parameter_value_task.cr_fix = "WHY"     # this is a stupid hack
    command.set_parameter_value_task.detChan = detChan
    command.set_parameter_value_task.name = sanitize_string(name)
    command.set_parameter_value_task.value = value
    return command.SerializeToString()


def adjust_offset_task_command(detChan: int, offset: float) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.adjust_offset_task.detChan = detChan
    command.adjust_offset_task.offset = offset
    return command.SerializeToString()

def trace_task_command(sampling_interval: int) -> bytes:
    command = commands_pb2.Command()
    command.id = get_next_task_id()
    command.trace_task.sampling_interval = sampling_interval
    return command.SerializeToString()

command_handlers = {
    "test_task": test_task_command,
    "init_handel_task": init_handel_task_command,
    "start_system_task": start_system_task_command,
    "get_acquisition_value_task": get_acquisition_value_task_command,
    "set_acquisition_value_task": set_acquisition_value_task_command,
    "get_parameter_value_task": get_parameter_value_task,
    "set_parameter_value_task": set_parameter_value_task,
    "adjust_offset_task": adjust_offset_task_command,
    "trace_task": trace_task_command,
}

# ------------------------------------------------- Response Handlers -------------------------------------------

# todo : add helper function that checks for escape characters that cause error, and add a value to the new character
# todo : error field to change the message length.

def handle_test_task_response(response):
    details = response.test_task_response
    timestamped_print(f"Response id: {response.id}: TestTaskResponse: {details.response_string}")
    return details.response_string

def handle_init_handel_task_response(response):
    details = response.init_handel_task_response
    timestamped_print(f"Response id: {response.id}: InitHandelTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err

def handle_start_system_task_response(response):
    details = response.start_system_task_response
    timestamped_print(f"Response id: {response.id}: StartSystemTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err

def handle_get_acquisition_value_task_response(response):
    details = response.get_acquisition_value_task_response
    timestamped_print(f"Response id: {response.id}: GetAcquisitionValueTaskResponse: return_value={details.return_value},"
                      f" xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err, details.return_value

def handle_set_acquisition_value_task_response(response):
    details = response.set_acquisition_value_task_response
    timestamped_print(f"Response id: {response.id}: SetAcquisitionValueTaskResponse: return_value={details.return_value},"
                      f" xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err, details.return_value

def handle_get_parameter_value_response(response):
    details = response.get_parameter_value_task_response
    timestamped_print(
        f"Response id: {response.id}: GetParameterValueTaskResponse: return_value={details.return_value},"
        f" xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err, details.return_value


def handle_set_parameter_value_response(response):
    details = response.set_parameter_value_task_response
    timestamped_print(
        f"Response id: {response.id}: SetParameterValueTaskResponse: return_value={details.return_value},"
        f" xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err, details.return_value

def handle_adjust_offset_task_response(response):
    details = response.adjust_offset_task_response
    timestamped_print(f"Response id: {response.id}: AdjustOffsetTaskResponse: xia_status: {details.xia_status}, other_err: {details.other_err}")
    return details.xia_status, details.other_err


def handle_trace_task_response(response):
    details = response.trace_task_response
    timestamped_print(f"Response id: {response.id}: TraceTaskResponse: num_channels: {details.num_channels}, "
                      f"trace_length: {details.trace_length}, elapsed_time: {details.elapsed_time}, "
                      f"timestamp: {details.timestamp}, xia_status: {details.xia_status}, other_err: {details.other_err}")

    traces = []
    for trace in details.trace:
        traces.append(trace.trace_data)

    # Print traces in columns
    if traces:
        max_trace_len = len(traces[0])
        for i in range(max_trace_len):
            row = [trace[i] for trace in traces]
            timestamped_print(f"Trace {i}: " + ", ".join(map(str, row)))

    return (
    details.num_channels, details.trace_length, details.elapsed_time, details.timestamp, traces, details.xia_status,
    details.other_err)


response_handlers = {
    "test_task_response": handle_test_task_response,
    "init_handel_task_response": handle_init_handel_task_response,
    "start_system_task_response": handle_start_system_task_response,
    "get_acquisition_value_task_response": handle_get_acquisition_value_task_response,
    "set_acquisition_value_task_response": handle_set_acquisition_value_task_response,
    "get_parameter_value_task_response": handle_get_parameter_value_response,
    "set_parameter_value_task_response": handle_set_parameter_value_response,
    "adjust_offset_task_response": handle_adjust_offset_task_response,
    "trace_task_response": handle_trace_task_response,
}

# --------------------------------------------- Helpers -------------------------------------------------------------


def sanitize_string(input_string: str) -> str:
    # Define the regex pattern for unsafe characters
    unsafe_characters = re.compile(r'[\r\n\t]')

    # Replace unsafe characters with an empty string
    sanitized_string = unsafe_characters.sub('', input_string)

    # remove non-printable characters:
    sanitized_string = ''.join(ch for ch in sanitized_string if ch.isprintable())

    return sanitized_string
