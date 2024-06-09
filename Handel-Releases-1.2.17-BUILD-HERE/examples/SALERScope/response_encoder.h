

/*
    Benjamin Waters | CSM SALER Research | 6/8/2024
*/


#ifndef RESPONSE_ENCODER_H
#define RESPONSE_ENCODER_H

#include "tasks.h"
#include "commands.pb-c.h"

void send_test_task_response(TestTaskArgs* args);
void send_init_handel_task_response(InitHandelTaskArgs* args);
void process_response(void *task_argument);


#endif // RESPONSE_ENCODER_H