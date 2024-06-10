

# Benjamin Waters | CSM SALER Research | 6/8/2024

import commands_pb2
from TimestampPrint import *

def handle_test_task_response(response):
    details = response.test_task_response
    timestamped_print(f"TestTaskResponse: {details.response_string}")
    return details.response_string

def handle_init_handel_task_response(response):
    details = response.init_handel_task_response
    timestamped_print(f"InitHandelTaskResponse: xia_status={details.xia_status}, other_err={details.other_err}")
    return details.xia_status, details.other_err

def test_task_command(user_string: str) -> commands_pb2.Command:
    return commands_pb2.Command(test_task=commands_pb2.TestTask(user_string=user_string))

def init_handel_task_command(file_path: str) -> commands_pb2.Command:
    return commands_pb2.Command(init_handel_task=commands_pb2.InitHandelTask(filePath=file_path))


# todo strip special characters (newlines/ carriage returns) from any strings

# todo make command wrappers for user to send values such as "example string" and "filepath"
command_handlers = {
    "test_task": commands_pb2.Command(test_task=commands_pb2.TestTask(user_string="example string")),
    "init_handel_task": commands_pb2.Command(init_handel_task=commands_pb2.InitHandelTask(filePath="ffs2.ini")),
}

response_handlers = {
    "test_task_response": handle_test_task_response,
    "init_handel_task_response": handle_init_handel_task_response,
}


