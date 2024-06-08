
/*
    Benjamin Waters | CSM SALER Research | 6/7/2024 
*/

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tasks.h"
#include "handel_api_queue.h"
#include "timestamp_print.h"
#include "commands.pb-c.h"
#include "task_decoder.h"


void handle_test_task(TestTask *task){
    
    TestTaskArgs* args;
    args->user_string = task->user_string;

    timestamped_printf("<handel_test_task>: User String: %s\n", args->user_string);

    HandelAPITask queue_task;
    queue_task.function = test_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_test_task>");

}

void handle_init_handel_task(InitHandelTask *task){
    /*
        build and queue init task
    */
}

void process_command(const uint8_t *data, size_t len) {
    Command *command = command__unpack(NULL, len, data);
    if (command == NULL) {
        fprintf(stderr, "Failed to parse command.\n");
        return;
    }

    switch (command->command_case) {
        case COMMAND__COMMAND_TEST_TASK:
            handle_test_task(command->test_task);
            break;
        case COMMAND__COMMAND_INIT_HANDEL_TASK:
            //handle_init_handel_task(command->init_handel_task);
            break;
        case COMMAND__COMMAND_GET_AQUISITION_VALUE_TASK:
            //handle_get_aquisition_value_task(command->get_aquisition_value_task);
            break;
        default:
            fprintf(stderr, "Unknown command.\n");
            break;
    }

    command__free_unpacked(command, NULL);
}







