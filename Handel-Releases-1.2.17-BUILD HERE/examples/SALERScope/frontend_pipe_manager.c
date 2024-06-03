
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#include "frontend_pipe_manager.h" 
#include "handel_api_queue.h"
#include "tasks.h"
#include "timestamp_print.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

CRITICAL_SECTION write_queue_lock;
CONDITION_VARIABLE writeQueueNotEmpty;
CONDITION_VARIABLE canRead; // New condition variable for read synchronization
CONDITION_VARIABLE canWrite; // New condition variable for write synchronization

CRITICAL_SECTION pipe_lock; // Critical section for pipe access

char writeQueue[MAX_WRITE_QUEUE_SIZE][BUFFER_SIZE];
int writeQueueTaskCount = 0;
BOOL shutdownWriteThread = FALSE;
BOOL shutdownReadThread = FALSE;

BOOL isWritePending = FALSE; // Flag to indicate pending write

void queue_pipe_write(const char* response) {
    EnterCriticalSection(&write_queue_lock);

    while (writeQueueTaskCount == MAX_WRITE_QUEUE_SIZE) {
        SleepConditionVariableCS(&writeQueueNotEmpty, &write_queue_lock, INFINITE);
    }

    strcpy(writeQueue[writeQueueTaskCount++], response);
    isWritePending = TRUE;
    WakeConditionVariable(&writeQueueNotEmpty);
    WakeConditionVariable(&canWrite); // Wake up write thread if waiting
    timestamped_printf("[pipe_write_queue]: queued task, queue size: %d\n", writeQueueTaskCount);

    LeaveCriticalSection(&write_queue_lock);
}

DWORD WINAPI PipeReadThread(LPVOID lpParam) {
    HANDLE hPipe = *(HANDLE*)lpParam;
    char buffer[BUFFER_SIZE];
    DWORD dwRead;
    BOOL fSuccess = TRUE;

    timestamped_printf("[PipeReadThread]: setup successful. waiting for pipe buffer\n"); print_pipe_state(hPipe);

    while (!shutdownReadThread) {
        EnterCriticalSection(&pipe_lock); // Enter critical section for pipe access

        while (isWritePending) {
            SleepConditionVariableCS(&canRead, &pipe_lock, INFINITE);
        }

        timestamped_printf("[PipeReadThread]: attempting to read pipe buffer\n"); print_pipe_state(hPipe);

        fSuccess = ReadFile(hPipe, buffer, BUFFER_SIZE, &dwRead, NULL);

        LeaveCriticalSection(&pipe_lock); // Leave critical section for pipe access

        if (!fSuccess || dwRead == 0) {
            if (GetLastError() == ERROR_BROKEN_PIPE || dwRead == 0) {
                timestamped_printf("[PipeReadThread]: Frontend disconnected.\n"); print_pipe_state(hPipe);
                shutdownWriteThread = TRUE;
                WakeConditionVariable(&writeQueueNotEmpty);
                break;
            } else {
                timestamped_printf("[PipeReadThread]: ReadFile failed, code=%d.\n", GetLastError()); print_pipe_state(hPipe);
                shutdownWriteThread = TRUE;
                WakeConditionVariable(&writeQueueNotEmpty);
                break;
            }
        }

        buffer[dwRead] = '\0';
        timestamped_printf("[PipeReadThread]: Received Command: %s\n", buffer); print_pipe_state(hPipe);

        // Queue the task for processing
        TestTaskArgs test_args;
        test_args.user_string = _strdup(buffer);

        HandelAPITask queue_task;
        queue_task.function = test_task;
        queue_task.argument = &test_args;

        queue_handel_api_task(&queue_task, "PipeReadThread");
    }
    timestamped_printf("[PipeReadThread]: Exiting\n"); print_pipe_state(hPipe);
    return 0;
}

DWORD WINAPI PipeWriteThread(LPVOID lpParam) {
    HANDLE hPipe = *(HANDLE*)lpParam;
    DWORD dwWritten;
    BOOL fSuccess = TRUE;

    timestamped_printf("[PipeWriteThread]: setup successful. waiting for write queue\n"); print_pipe_state(hPipe);

    while (!shutdownWriteThread) {
        EnterCriticalSection(&write_queue_lock);

        while (writeQueueTaskCount == 0 && !shutdownWriteThread) {
            timestamped_printf("[PipeWriteThread]: sleeping\n"); print_pipe_state(hPipe);
            SleepConditionVariableCS(&writeQueueNotEmpty, &write_queue_lock, INFINITE);
        }

        if (shutdownWriteThread) {
            LeaveCriticalSection(&write_queue_lock);
            break;
        }
        timestamped_printf("[PipeWriteThread]: waking up\n"); print_pipe_state(hPipe);

        char response[BUFFER_SIZE];
        strcpy(response, writeQueue[0]);
        memmove(writeQueue, writeQueue + 1, sizeof(writeQueue[0]) * (writeQueueTaskCount - 1));
        writeQueueTaskCount--;
        isWritePending = TRUE;

        LeaveCriticalSection(&write_queue_lock);

        EnterCriticalSection(&pipe_lock); // Enter critical section for pipe access

        timestamped_printf("[PipeWriteThread]: writing response to pipe buffer\n"); print_pipe_state(hPipe);
        fSuccess = WriteFile(hPipe, response, strlen(response), &dwWritten, NULL);

        if (!fSuccess || dwWritten == 0) {
            timestamped_printf("[PipeWriteThread]: WriteFile failed, code=%d.\n", GetLastError()); print_pipe_state(hPipe);
            LeaveCriticalSection(&pipe_lock);
            break;
        }

        isWritePending = FALSE;
        WakeConditionVariable(&canRead); // Wake up read thread if waiting

        LeaveCriticalSection(&pipe_lock); // Leave critical section for pipe access
    }
    timestamped_printf("[PipeWriteThread]: Exiting\n"); print_pipe_state(hPipe);
    return 0;
}

DWORD WINAPI FrontendPipeManagerThread(LPVOID lpParam) {
    ThreadInfo* info = (ThreadInfo*)lpParam;
    int thread_id = info->thread_id;
    char* thread_name = info->name;

    timestamped_printf("[%s]: thread created, thread_id=%d\n", thread_name, thread_id); 

    HANDLE hPipe;
    BOOL fConnected = FALSE;

    InitializeCriticalSection(&write_queue_lock);
    InitializeCriticalSection(&pipe_lock); // Initialize the new critical section
    InitializeConditionVariable(&writeQueueNotEmpty);
    InitializeConditionVariable(&canRead); // Initialize the new condition variable
    InitializeConditionVariable(&canWrite); // Initialize the new condition variable

    while (1) {
        hPipe = CreateNamedPipe(
            PIPE_NAME,
            PIPE_ACCESS_DUPLEX,
            PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_WAIT,
            PIPE_UNLIMITED_INSTANCES,
            BUFFER_SIZE,
            BUFFER_SIZE,
            0,
            NULL);

        if (hPipe == INVALID_HANDLE_VALUE) {
            timestamped_printf("[%s]: CreatePipeName failed, code=%d.\n", thread_name, GetLastError()); print_pipe_state(hPipe);
            return 1;
        }

        timestamped_printf("[%s]: Waiting for frontend connection...\n", thread_name); print_pipe_state(hPipe);
        fConnected = ConnectNamedPipe(hPipe, NULL) ?
            TRUE : (GetLastError() == ERROR_PIPE_CONNECTED);

        if (!fConnected) {
            timestamped_printf("[%s]: ConnectNamedPipe failed, code=%d.\n", thread_name, GetLastError()); print_pipe_state(hPipe);
            CloseHandle(hPipe);
            return 1;
        }

        timestamped_printf("[%s]: Connection Successful\n", thread_name);

        // Create read and write threads
        shutdownWriteThread = FALSE;
        shutdownReadThread = FALSE;
        HANDLE hReadThread = CreateThread(NULL, 0, PipeReadThread, &hPipe, 0, NULL);
        if (hReadThread == NULL) {
            timestamped_printf("[%s]: Error creating read thread: code=%d\n", thread_name, GetLastError()); print_pipe_state(hPipe);
            CloseHandle(hPipe);
            continue;
        }

        HANDLE hWriteThread = CreateThread(NULL, 0, PipeWriteThread, &hPipe, 0, NULL);
        if (hWriteThread == NULL) {
            timestamped_printf("[%s]: Error creating write thread: code=%d\n", thread_name, GetLastError()); print_pipe_state(hPipe);
            CloseHandle(hReadThread);
            CloseHandle(hPipe);
            continue;
        }

        WaitForSingleObject(hReadThread, INFINITE);
        WaitForSingleObject(hWriteThread, INFINITE);

        CloseHandle(hReadThread);
        CloseHandle(hWriteThread);
        CloseHandle(hPipe);
    }

    DeleteCriticalSection(&write_queue_lock);
    DeleteCriticalSection(&pipe_lock); // Delete the new critical section
    return 0;
}

// Example usage of the timestamped_printf function to print the state of the pipe
// Print pipe state in a readable format

BOOL print_pipe = FALSE; // global for printing pipe

void print_pipe_state(HANDLE hPipe) {
    if(!print_pipe){
        return;
    }

    DWORD state;
    BOOL result = GetNamedPipeHandleState(
        hPipe,
        &state,        // lpState
        NULL,          // lpCurInstances
        NULL,          // lpMaxCollectionCount
        NULL,          // lpCollectDataTimeout
        NULL,          // lpUserName
        0              // nMaxUserNameSize
    );

    if (result) {
        timestamped_printf("Pipe state: ");
        if (state & PIPE_NOWAIT) {
            printf("PIPE_NOWAIT ");
        }
        if (state & PIPE_READMODE_BYTE) {
            printf("PIPE_READMODE_BYTE ");
        }
        if (state & PIPE_READMODE_MESSAGE) {
            printf("PIPE_READMODE_MESSAGE ");
        }
        if (state & PIPE_TYPE_BYTE) {
            printf("PIPE_TYPE_BYTE ");
        }
        if (state & PIPE_TYPE_MESSAGE) {
            printf("PIPE_TYPE_MESSAGE ");
        }
        printf("\n");
    } else {
        timestamped_printf("Failed to get pipe state, error code: %d\n", GetLastError());
    }
}

