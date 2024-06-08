
#ifndef TASK_DECODER_H
#define TASK_DECODER_H

#include "commands.pb-c.h"

void handle_test_task(TestTask *task);
void handle_init_handel_task(InitHandelTask *task);




void process_command(const uint8_t *data, size_t len);


#endif // TASK_DECODER_H