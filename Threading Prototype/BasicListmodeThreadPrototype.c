//Benjamin Waters | CSM SALER Research | 5/24/2024


/*
    This prototype will simulate a listmode implementation that uses threads to queue Handel API calls on a main thread,
    since Handel is not thread safe, each thread will handle logic for moving data around and making certain requests,
    but won't explicitly call the API

*/

#include <stdio.h>
#include <windows.h>


// queue management ---------------------------------------------------------------------------------------------

typedef struct{                 // Queue Entries
    void (*function)(void*);
    void* argument;             // <----- needs argument struct for each function
} HandelAPITask;

#define MAX_HANDLE_TASKS 20
HandelAPITask handelAPIqueue[MAX_HANDEL_TASKS];
int queueTaskCount = 0;     // current number of tasks
int totalTaskCount = 0;     // total tasked called, used to create ID


CRITICAL_SECTION api_queue_lock;
CONDITION_VARIABLE queueNotEmpty;
CONDITION_VARIABLE queueNotFull;


void priority_queue_handel_api_task(HandelAPITask* task) {
    EnterCriticalSection(&api_queue_lock);

    // make sure the queue is not full
    while (queueTaskCount == MAX_HANDEL_TASKS) {
        SleepConditionVariableCS(&queueNotFull, &api_queue_lock, INFINITE);
    }

    // shift tasks to the right to make space for the new task at the front
    for (int i = queueTaskCount; i > 0; i--) {
        handelAPIqueue[i] = handelAPIqueue[i - 1];
    }

    handelAPIqueue[0] = *task; // add task to the front of the queue
    queueTaskCount++;
    WakeConditionVariable(&queueNotEmpty);

    LeaveCriticalSection(&api_queue_lock);
}

// caller is the thread name who made the queue call
void queue_handel_api_task(HandelAPITask* task, char* caller){
    EnterCriticalSection(&api_queue_lock);

    // make sure queue is not full
    while (queueTaskCount == MAX_HANDEL_TASKS){
        SleepConditionVariableCS(&queueNotFull, &api_queue_lock, INFINITE);
    }

    handelAPIqueue[queueTaskCount++] = *task;        // add task to queue
    printf("Task Queued from [%s], queue size: %d\n", caller, queueTaskCount);

    WakeAllConditionVariable(&queueNotEmpty);       // wake up the task executer

    LeaveCriticalSection(&api_queue_lock);
}

void execute_handel_api_task(){
    EnterCriticalSection(&api_queue_lock);

    // make sure there is at least one task in the queue
    while (queueTaskCount == 0) {
        SleepConditionVariableCS(&queueNotEmpty, &api_queue_lock, INFINITE);
    }

    HandelAPITask task = handelAPIqueue[0];              // get the task
    for(int i = 0; i < queueTaskCount - 1; i++){
        handelAPIqueue[i] = handelAPIqueue[i+1];     // update the queue
    }
    queueTaskCount--;

    WakeConditionVariable(&queueNotFull);       // notify queue function that queue is available
    LeaveCriticalSection(&api_queue_lock);

    task.function(task.argument);
    totalTaskCount++; // tasks completed
}


// Task Example --------------------------------------------------------------------------------------------------

typedef struct{
    int detChan;
    char buf; 
    int return_thread_id;   // <---- thread that queued the task
    unsigned short isFull;  // <- isFull ---------- return variable
    int status_code;        // error codes
    HANDLE event;           // event to signal the task completion

} get_buffer_status_task_arguments;


void get_buffer_status_task(void* arg){           
    
    // Check if arg is null
    if (arg == NULL) {
        printf("Error: arg is NULL in get_buffer_status_task\n");
        return;
    }

    get_buffer_status_task_arguments *args = (get_buffer_status_task_arguments*)arg;

    int detChan = args->detChan;
    char buf = args->buf;
    int return_thread_id = args->return_thread_id;

    //simulate the function, Handel API Calls Here

    unsigned short isFull = (1==1); // for now set to true so that the program progresses
    printf("Executing task from thread %d :: get_buffer_status_task: xiaGetRunData(%d, buffer_full_%c, (void *)&isFull)) \n", return_thread_id, detChan, buf);
    //Sleep(50);

    // ------- Handel calls done
    args->status_code = 0;  // return the status of xiaGetRunData
    args->isFull = isFull;  // return the value
    SetEvent(args->event);  // signal the event completion
}

// --------------------------------------------- Thread Functions --------------------------------------------


// listmode worker thread which queues the API Calling thread with requests for specific detectors
DWORD WINAPI WorkerThread(LPVOID lpParam){
    int thread_id = *(int*) lpParam;

    printf("Thread ID:%d opened successfully\n", thread_id);
    
    // structs will be local to the threads and only created and destroyed when the thread is
    get_buffer_status_task_arguments gbst_args;
    gbst_args.detChan = thread_id * 32;      // will need to get detChan from lpParam or (thread_id * 32)
    gbst_args.buf = 'a'; 
    gbst_args.return_thread_id = thread_id;
    gbst_args.event = CreateEvent(NULL, FALSE, FALSE, NULL);
    gbst_args.isFull = 0;

    if (gbst_args.event == NULL) {
        printf("CreateEvent error: %d\n", GetLastError());
        return 1;   // TODO go to error handler
    }

    HandelAPITask gbst;
    gbst.function = get_buffer_status_task;
    gbst.argument = &gbst_args;  // update the args

    // wait for condition variable
    
    // like the wait for buffer function
    while(!gbst_args.isFull){
        
        // ask main thread to get the buffer status and return to this thread
        gbst.argument = &gbst_args;  // update the args
        queue_handel_api_task(&gbst, "[caller_name]");      
        printf("Thread ID:%d queued get_buffer_status_task\n", thread_id);  

        //wait for event to come back
        WaitForSingleObject(gbst_args.event, INFINITE);
        ResetEvent(gbst_args.event);

        //do error check, go to error handling if error

    }

    // done with wait buffer function


    // implement read buffer function for queue
    // create a write event and notify the file writing thread
    // switch buffers
    // repeat until thread is killed

    CloseHandle(gbst_args.event);
    
    return 0;
}



int main(void) {
    // Initialize critical section and condition variables
    InitializeCriticalSection(&api_queue_lock);
    InitializeConditionVariable(&queueNotEmpty);
    InitializeConditionVariable(&queueNotFull);

    // Number of worker threads
    const int numThreads = 4;
    HANDLE threads[numThreads];
    int thread_ids[numThreads];

    // Create worker threads
    for (int i = 0; i < numThreads; i++) {
        thread_ids[i] = i;
        threads[i] = CreateThread(NULL, 0, WorkerThread, &thread_ids[i], 0, NULL);

        if (threads[i] == NULL) {
            printf("Error creating worker thread %d\n", i);
            // Clean up previously created threads and resources
            for (int j = 0; j < i; j++) {
                CloseHandle(threads[j]);
            }
            DeleteCriticalSection(&api_queue_lock);
            return 1;
        }
    }

    // Main loop to execute tasks (simplified example)
    while (totalTaskCount < 4) { // Adjust condition as needed
        execute_handel_api_task();
        Sleep(100); // Simulate work
    }

    // Wait for all worker threads to complete
    WaitForMultipleObjects(numThreads, threads, TRUE, INFINITE);

    // Clean up
    for (int i = 0; i < numThreads; i++) {
        CloseHandle(threads[i]);
    }
    DeleteCriticalSection(&api_queue_lock);

    return 0;
}





