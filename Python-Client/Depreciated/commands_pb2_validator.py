

# ignore squiggles from this:
from commands_pb2 import TestTask, InitHandelTask, GetAquisitionValueTask, Command

# Create an instance of TestTask
test_task = TestTask(user_string="example string")

# Create an instance of Command with a test_task
command = Command(test_task=test_task)

# Serialize to a string
serialized = command.SerializeToString()

print(serialized)

# Deserialize from a string
command2 = Command()
command2.ParseFromString(serialized)

print(command2)