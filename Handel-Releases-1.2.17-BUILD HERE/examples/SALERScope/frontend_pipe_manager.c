
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#include "frontend_pipe_manager.h"
#include "handel_api_queue.h"
#include "tasks.h"
#include <stdio.h>
#include <stdlib.h>

#define BUFFER_SIZE 1024
#define PIPE_NAME   "\\\\.\\pipe\\SALERInterfacePipe"

// Runs the frontend communication
DWORD WINAPI FrontendPipeManagerThread(LPVOID lpParam){
    
    //unpack the thread info
    ThreadInfo* info = (ThreadInfo*)lpParam;
    int thread_id = info->thread_id;
    char* thread_name = info->name;

    printf("[%s]: thread created, thread_id=%d\n", thread_name, thread_id);


    //Outer loop: setup or reset pipe and wait for connections

    HANDLE hPipe;
    char buffer[BUFFER_SIZE];               
    DWORD dwRead, dwWritten;

    BOOL fSuccess = TRUE;
    BOOL fConnected = FALSE;

    while(1){

        // create the pipe
        hPipe = CreateNamedPipe(
            PIPE_NAME,
            PIPE_ACCESS_DUPLEX,     //rw
            PIPE_TYPE_MESSAGE | 
            PIPE_READMODE_MESSAGE |     
            PIPE_WAIT,                  //blocking mode
            PIPE_UNLIMITED_INSTANCES,
            BUFFER_SIZE,                // out buffer
            BUFFER_SIZE,                // in buffer
            0,
            NULL    
        );

        if (hPipe == INVALID_HANDLE_VALUE){
            printf("[%s]: CreatePipeName failed, code=%d.\n", thread_name, GetLastError());
            return 1;   // go to error cleaning
        }

        printf("[%s]: Waiting for frontend connection...\n", thread_name);
        fConnected = ConnectNamedPipe(hPipe, NULL) ?
                        TRUE : (GetLastError() == ERROR_PIPE_CONNECTED);

        if (!fConnected) {
            printf("[%s]: ConnectNamedPipe failed, code=%d.\n", thread_name, GetLastError());
            CloseHandle(hPipe);
            return 1;
        }

        printf("[%s]: Connection Successful\n", thread_name);

        //Inner loop read and queue commands
        while (1) {
            fSuccess = ReadFile(
                hPipe,        // handle to pipe
                buffer,       // buffer to receive data
                BUFFER_SIZE,  // size of buffer
                &dwRead,      // number of bytes read
                NULL);        // not overlapped I/O

            if (!fSuccess || dwRead == 0) {
                if (GetLastError() == ERROR_BROKEN_PIPE) {
                    printf("[%s]: Frontend disconnected.\n", thread_name);
                } else {
                    printf("[%s]: ReadFile failed, code=%d.\n", thread_name, GetLastError());
                }
                break;
            }

            buffer[dwRead] = '\0';  // add the null terminator
            printf("[%s]: Received Command: %s\n", thread_name, buffer);
            

            // decode json:

            /*
                -get task type
                -build argument struct
                -throw error if not valid
                -build a generic task struct
                -queue it ->
            
            */

            // setup a test task,,,, need way to call this as a command
            TestTaskArgs test_args;
            test_args.user_string = buffer;
            
            HandelAPITask queue_task;
            queue_task.function = test_task;
            queue_task.argument = &test_args;

            // QUEUE to API GOES HERE
            queue_handel_api_task(&queue_task, thread_name);

            /*
                how do i get the info back here, or should i open 2 threads to manage the pipe, one for recieveing, one for managing.
            
            
            */
            //encode json response

            char response[50] = "RESPONSE_FROM_BACKEND";

            sprintf(response, "RECIEVED COMMAND: %s", buffer);

            fSuccess = WriteFile(
                hPipe,        // handle to pipe
                response,     // buffer to write from
                strlen(response), // number of bytes to write
                &dwWritten,   // number of bytes written
                NULL);        // not overlapped I/O

            if (!fSuccess || dwWritten == 0) {
                printf("[%s]: WriteFile failed, GLE=%d.\n", thread_name, GetLastError());
                break;
            }
        }

        printf("[%s]: connection lost\n", thread_name);
        CloseHandle(hPipe);

    }
    
    printf("[%s]: A critical error occured\n", thread_name);
    if(hPipe != NULL){
        CloseHandle(hPipe);
    }

    return 0;
}



