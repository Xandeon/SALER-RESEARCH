
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/


#ifndef HANDEL_API_QUEUE_H
#define HANDEL_API_QUEUE_H

#include <windows.h>


typedef struct {
    void (*function)(void*);
    void* argument;
    CONDITION_VARIABLE* variable;
} HandelAPITask;

#define MAX_HANDEL_TASKS 20

extern CRITICAL_SECTION api_queue_lock;
extern CONDITION_VARIABLE queueNotEmpty;
extern CONDITION_VARIABLE queueNotFull;

void priority_queue_handel_api_task(HandelAPITask* task);
void queue_handel_api_task(HandelAPITask* task, char* caller);
void execute_handel_api_task();

#endif // HANDEL_API_QUEUE_H
