
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#include "handel_api_queue.h"
#include "tasks.h"
#include "frontend_pipe_manager.h"
#include "timestamp_print.h"
#include "response_encoder.h"
#include "listmode_threads.h"

#include <stdio.h>

CRITICAL_SECTION api_queue_lock;
CONDITION_VARIABLE queueNotEmpty;
CONDITION_VARIABLE queueNotFull;

HandelAPITask handelAPIqueue[MAX_HANDEL_TASKS];
int queueTaskCount = 0;
int totalTaskCount = 0;


void priority_queue_handel_api_task(HandelAPITask* task, char* caller) {
    EnterCriticalSection(&api_queue_lock);

    while (queueTaskCount == MAX_HANDEL_TASKS) {
        if (get_shutdown_flag_setting()) {
            LeaveCriticalSection(&api_queue_lock);
            return;
        }

        SleepConditionVariableCS(&queueNotFull, &api_queue_lock, INFINITE);
    }

    for (int i = queueTaskCount; i > 0; i--) {
        handelAPIqueue[i] = handelAPIqueue[i - 1];
    }

    handelAPIqueue[0] = *task;
    queueTaskCount++;
    timestamped_printf("[handel_api_queue]: added task from [%s], queue size: %d\n", caller, queueTaskCount);
    WakeConditionVariable(&queueNotEmpty);

    LeaveCriticalSection(&api_queue_lock);
}

void queue_handel_api_task(HandelAPITask* task, char* caller) {
    EnterCriticalSection(&api_queue_lock);

    while (queueTaskCount == MAX_HANDEL_TASKS) {
        if (get_shutdown_flag_setting()) {
            LeaveCriticalSection(&api_queue_lock);
            return;
        }

        SleepConditionVariableCS(&queueNotFull, &api_queue_lock, INFINITE);
    }

    handelAPIqueue[queueTaskCount++] = *task;
    timestamped_printf("[handel_api_queue]: added task from [%s], queue size: %d\n", caller, queueTaskCount);

    WakeAllConditionVariable(&queueNotEmpty);
    LeaveCriticalSection(&api_queue_lock);
}

void execute_handel_api_task() {
    EnterCriticalSection(&api_queue_lock);

    while (queueTaskCount == 0) {
        SleepConditionVariableCS(&queueNotEmpty, &api_queue_lock, INFINITE);
        timestamped_printf("stuck in infinite loop\n");
    }

    HandelAPITask task = handelAPIqueue[0];
    for (int i = 0; i < queueTaskCount - 1; i++) {
        handelAPIqueue[i] = handelAPIqueue[i + 1];
    }
    queueTaskCount--;
    timestamped_printf("<execute_handel_api_task>: Executing task, queue size: %d\n", queueTaskCount);

    WakeConditionVariable(&queueNotFull);
    LeaveCriticalSection(&api_queue_lock);

    task.function(task.argument); // <- run the task
    totalTaskCount++;

    TaskRoute task_route = ((TestTaskArgs*)task.argument)->route;

    if(task_route == TASK_ROUTE_SEND_RESPONSE){
        TaskType task_type = ((TestTaskArgs*)task.argument)->type;
        // Create the task wrapper and pass it to process_response
        TaskWrapper task_wrapper = { .type = task_type, .args = task.argument };
        process_response(&task_wrapper);    
    }else if(task_route == TASK_ROUTE_SEND_INTERNAL){
 
        //tell the thread that called the task to wake up and do something with the data
        if(!get_shutdown_flag_setting()){ 
            
            DefaultInternalTask* argument = (DefaultInternalTask*)task.argument;

            EnterCriticalSection(&(argument->cs));
            argument->task_complete = 1;
            WakeConditionVariable(&(argument->cv));
            LeaveCriticalSection(&(argument->cs));
        }

    }


}


