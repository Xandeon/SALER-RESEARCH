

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

# todo strip special characters (newlines/ carriage returns) from any strings


command_handlers = {
    "test_task": test_task_command,
    "init_handel_task": init_handel_task_command,
}

# ------------------------------------------------- Response Handlers -------------------------------------------


def handle_test_task_response(response):
    details = response.test_task_response
    timestamped_print(f"Response id: {response.id}: TestTaskResponse: {details.response_string}")
    return details.response_string


def handle_init_handel_task_response(response):
    details = response.init_handel_task_response
    timestamped_print(f"Response id: {response.id}: InitHandelTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err


response_handlers = {
    "test_task_response": handle_test_task_response,
    "init_handel_task_response": handle_init_handel_task_response,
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
