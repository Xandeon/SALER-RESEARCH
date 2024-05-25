// Benjamin Waters | following tutorials


#include <stdio.h>
#include <windows.h>


// set up threadpool task

typedef struct{
    void (*function)(void*);
    void* argument;
} ThreadPoolTask;


#define MAX_TASKS 10
ThreadPoolTask taskQueue[MAX_TASKS];
int taskCount = 0;

#define NUM_THREADS 4
HANDLE threads[NUM_THREADS];
int thread_ids[NUM_THREADS];

CRITICAL_SECTION queueLock;
CONDITION_VARIABLE queueNotEmpty;
CONDITION_VARIABLE queueNotFull;


DWORD WINAPI ThreadPoolWorker(LPVOID lpParam){
    
    int thread_id = *(int*) lpParam;
    while(1){
        EnterCriticalSection(&queueLock);

        while(taskCount == 0){
            SleepConditionVariableCS(&queueNotEmpty, &queueLock, INFINITE); // something else wakes up this thread worker
        }

        ThreadPoolTask task = taskQueue[0];             // we get the first task in a task queue
        for (int i = 0; i < taskCount - 1; i++){
            taskQueue[i] = taskQueue[i+1];              // and then shift the queue, 
        }
        taskCount--;                                    //  reduce the tasks in the queue

        WakeConditionVariable(&queueNotFull);           // notify other workers that may fill the queue
        LeaveCriticalSection(&queueLock);

        //run the task
        printf("Thread %d, Starting Task %d -- ", thread_id, *(int*)task.argument);
        task.function(task.argument);
    }

    return 0;
}


void ThreadPoolInit(){

    InitializeCriticalSection(&queueLock);
    InitializeConditionVariable(&queueNotEmpty);
    InitializeConditionVariable(&queueNotFull);

    for(int i = 0; i < NUM_THREADS; i++){
        thread_ids[i] = i;
        threads[i] = CreateThread(NULL, 0, ThreadPoolWorker, &thread_ids[i], 0, NULL);
    }

}


void ThreadPoolShutdown(){
    for(int i = 0; i < NUM_THREADS; i++){
        TerminateThread(threads[i], 0);
        CloseHandle(threads[i]);
    }
    DeleteCriticalSection(&queueLock);
}


void ThreadPoolSubmit(void (*function)(void*), void* argument){
    EnterCriticalSection(&queueLock);

    while(taskCount == MAX_TASKS){
        SleepConditionVariableCS(&queueNotFull, &queueLock, INFINITE);
    }

    ThreadPoolTask task;            // initialiaze a task 
    task.function = function;
    task.argument = argument;
    taskQueue[taskCount++] = task; // add task to the queue

    LeaveCriticalSection(&queueLock);
}

void exampleTask(void* arg){
    int taskId = *(int*) arg;
    printf("Executing Task %d\n", taskId);
    Sleep(1000);
}


int main(void){
    ThreadPoolInit();
    

    int taskIds[MAX_TASKS];
    for(int i = 0; i < MAX_TASKS; i++){
        taskIds[i] = i;
        ThreadPoolSubmit(exampleTask, &taskIds[i]);
    }

    Sleep(5000);


    ThreadPoolShutdown;
    return 0;
}
