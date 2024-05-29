

#include "tasks.h"
#include <stdio.h>

void test_task(void* arg) {
    if (arg == NULL) {
        printf("Error: arg is NULL in test_task\n");
        return;
    }

    TestTaskArgs* args = (TestTaskArgs*)arg;
    printf("test_task: user provide string: %s\n", args->user_string);

    
}
