

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "timestamp_print.h"
#include "frontend_pipe_manager.h"
#include "tasks.h"
#include "response_encoder.h"
#include "commands.pb-c.h"

/* Function to encode and send TestTaskResponse
*/ 
void send_test_task_response(TestTaskArgs* args){
    TestTaskResponse response = TEST_TASK_RESPONSE__INIT;
    response.response_string = args->user_string;

    size_t len = test_task_response__get_packed_size(&response);
    uint8_t *buffer = (uint8_t *)malloc(len);
    if (!buffer) {
        fprintf(stderr, "Failed to allocate memory for response buffer\n");
        return;
    }
    test_task_response__pack(&response, buffer);

    queue_pipe_write((char *)buffer);

    free(buffer);
}

/* Function to encode and send InitHandelTaskResponse
*/
void send_init_handel_task_response(InitHandelTaskArgs* args){
    InitHandelTaskResonse response = INIT_HANDEL_TASK_RESONSE__INIT;
    response.xia_status = args->xia_status;
    response.other_err = args->other_err;

    //serialize response
    size_t len = init_handel_task_resonse__get_packed_size(&response);
    uint8_t *buffer = (uint8_t *)malloc(len);
    if(buffer == NULL){goto error;}
    init_handel_task_resonse__pack(&response, buffer);
    
    queue_pipe_write((char *)buffer);
    goto done;
error:
    timestamped_printf("<send_init_handle_task_response>: There was an error preparing the response\n");

done:
    free(buffer);
    free(args->filePath);
    free(args);

    return;

}


/* process responses
*/
void process_response(TaskWrapper *task_wrapper) {
    if (task_wrapper == NULL || task_wrapper->args == NULL) {
        fprintf(stderr, "<process_response>: Error: task_wrapper or args is NULL\n");
        return;
    }

    TaskType type = task_wrapper->type;  // Read the type field

    switch (type) {
        case TASK_TYPE_TEST:
            send_test_task_response((TestTaskArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_INIT_HANDEL:
            send_init_handel_task_response((InitHandelTaskArgs *)task_wrapper->args);
            break;
        default:
            timestamped_printf("<process_response>: Unknown task_argument type\n");
            break;
    }
}
