

/* Benjamin Waters | CSM SALER Research | Created 5/28/2024
    - This is the main thread for the SALER Interface. All XIA API calls will be made on this thread,
    - it will also initialize other threads in the thread pool or on the fly, and initiliaze the GUI
*/


/*
    Bare Minimum Components: 5/28/2024
        PipeManagementThread
        HandelAPIqueue
        Main Thread

        Today:
        - Implement Pipe Management Thread
        - Implement The Queue / Main thread,
            - all the main thread should do is spawn a bunch of threads, and then indefinitely run the queue
        - Implement Get Variable Task
            - query handel for the variable
            - return status codes and value
        - Implement Variable Change task
            - should be queued by the the pipe management thread onto the API Queue
            - exectution should set the variable, and check the variable what handel actually set it too
            - return should include the status code and what the variable was set to.
*/


#include <stdio.h>
#include <windows.h>
#include <signal.h>     // for future crash handling

#include "frontend_pipe_manager.h"
#include "handel_api_queue.h"
#include "timestamp_print.h"
#include "tasks.h"

#include "listmode_threads.h"



int main(void){

    int return_value = 0;
    init_timestamp(1, 0); // use microsecond precision / do not include date

    init_listmode_vars(); // initialize critical sections for Listmode

    // Initialize critical section and condition variables
    InitializeCriticalSection(&api_queue_lock);
    InitializeConditionVariable(&queueNotEmpty);
    InitializeConditionVariable(&queueNotFull);

    //setup thread pool
    int numThreads = 0;
    HANDLE threads[10]; 

    //spawn the pipe mamanger thread -------------------------------------------- pipe manager
    char* pipe_manager_name = "frontend_pipe_manager_thread";
    int pipe_manager_id = 0;
    
    ThreadInfo pipe_manager_info;
    pipe_manager_info.thread_id = pipe_manager_id;
    pipe_manager_info.name = pipe_manager_name;

    threads[0] = CreateThread(NULL, 0, FrontendPipeManagerThread, &pipe_manager_info, 0, NULL);
    if(threads[0] == NULL){
        timestamped_printf("[MAIN]: Error creating %s: code=%d\n", pipe_manager_name, GetLastError());
        goto error;
    }
    numThreads++;

    // set up any other persistet threads here

    // timestamped_printf("Starting init_handel_task in test_task_no_args;");                   // <-------------------- run test tasks here
   
    // Main loop to execute tasks (simplified example)
    timestamped_printf("[MAIN]: setup successful, waiting for queue items\n");
    while (1) {                         // todo Adjust condition to allow user to kill program nicely
        
        timestamped_printf("<MAIN>: debug A\n");
        
        execute_handel_api_task();
        /*
            add break condition here
        */
        timestamped_printf("<MAIN>: debug B\n");

    }

    goto cleanup; // if the code gets here no error occured and we skip over it


error:
    return_value = 1;
    goto cleanup;

cleanup:
    
    for(int i=0; i < numThreads; i++){
        CloseHandle(threads[i]);
    }
    DeleteCriticalSection(&api_queue_lock);
    cleanup_listmode_vars();
    
    return 0;

}