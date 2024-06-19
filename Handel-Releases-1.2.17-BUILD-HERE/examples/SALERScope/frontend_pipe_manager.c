
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#include "frontend_pipe_manager.h" 
#include "handel_api_queue.h"
#include "tasks.h"
#include "timestamp_print.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include "tasks.h"
#include "task_decoder.h"
#include "commands.pb-c.h"
#include "color_console.h"

CRITICAL_SECTION write_queue_lock;
CONDITION_VARIABLE writeQueueNotEmpty;


typedef struct {
    uint8_t buffer[BUFFER_SIZE];
    size_t length;
} WriteQueueItem;

WriteQueueItem writeQueue[MAX_WRITE_QUEUE_SIZE];
int writeQueueTaskCount = 0;
BOOL shutdownWriteThread = FALSE;
BOOL shutdownReadThread = FALSE;


/* adds a response to to the write queue
    max size = BUFFER_SIZE
*/
void queue_pipe_write(const uint8_t* response, size_t length) {
    EnterCriticalSection(&write_queue_lock);

    while (writeQueueTaskCount == MAX_WRITE_QUEUE_SIZE) {
        SleepConditionVariableCS(&writeQueueNotEmpty, &write_queue_lock, INFINITE);
    }

    memcpy(writeQueue[writeQueueTaskCount].buffer, response, length);
    writeQueue[writeQueueTaskCount].length = length;
    writeQueueTaskCount++;

    WakeConditionVariable(&writeQueueNotEmpty);
    timestamped_printf("[pipe_write_queue]: queued task, queue size: %d\n", writeQueueTaskCount);

    LeaveCriticalSection(&write_queue_lock);
}

/*
    thread that handles messages from the frontend
*/
DWORD WINAPI PipeReadThread(LPVOID lpParam){
    HANDLE hPipe = *(HANDLE*)lpParam;
    char buffer[BUFFER_SIZE];
    DWORD dwRead;
    BOOL fSuccess = TRUE;

    timestamped_printf("[PipeReadThread]: setup successful. waiting for pipe buffer\n"); print_pipe_state(hPipe);

    while (!shutdownReadThread) {

        // ------------------------------------------ read the in pipe ----------------------------------------------------
        fSuccess = ReadFile(hPipe, buffer, BUFFER_SIZE, &dwRead, NULL);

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


        //Strip carriage return characters (0d in front of command hex)
        char clean_buffer[BUFFER_SIZE];
        int clean_index = 0;
        for (DWORD i = 0; i < dwRead; ++i) {
            if (buffer[i] != '\r') {
                clean_buffer[clean_index++] = buffer[i];
            }
        }

        // Log the received data
        timestamped_printf("[PipeReadThread]: Received data (hex): ");
        log_out_hex((uint8_t *)clean_buffer, clean_index);

        // Decode protocol buffers command
        process_command((const uint8_t *)clean_buffer, clean_index); 
        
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

        // ----------------------------------------- operate the write queue ---------------------------------------
        EnterCriticalSection(&write_queue_lock);

        while (writeQueueTaskCount == 0 && !shutdownWriteThread) {
            timestamped_printf("[PipeWriteThread]: sleeping\n"); print_pipe_state(hPipe);
            SleepConditionVariableCS(&writeQueueNotEmpty, &write_queue_lock, INFINITE);
        }

        if (shutdownWriteThread) {
            LeaveCriticalSection(&write_queue_lock);
            break;
        }
        timestamped_printf("[PipeWriteThread]: waking up to perform write task\n"); print_pipe_state(hPipe);

        WriteQueueItem response = writeQueue[0];
        memmove(writeQueue, writeQueue + 1, sizeof(writeQueue[0]) * (writeQueueTaskCount - 1));
        writeQueueTaskCount--;

        LeaveCriticalSection(&write_queue_lock);

        // ------------------------------------------ write to pipe ------------------------------------------------
        
        setConsoleColor(CMD_COLOR_GREEN);
        timestamped_printf("[PipeWriteThread]: response length (bytes): %d\n", response.length);
        if(response.length > BUFFER_SIZE){
            int num_chunks = (int)((int)response.length / BUFFER_SIZE) + 1;
            timestamped_printf("[PipeWriteThread]: buffer size is: %d, require chunks: %d\n", BUFFER_SIZE, num_chunks);
        }
        setConsoleColor(CMD_COLOR_RESET);
        
        fSuccess = WriteFile(hPipe, response.buffer, response.length, &dwWritten, NULL);

        if (!fSuccess || dwWritten == 0) {
            timestamped_printf("[PipeWriteThread]: WriteFile failed, code=%d.\n", GetLastError()); print_pipe_state(hPipe);
            break;
        }

        timestamped_printf("[PipeWriteThread]: Sent data (hex): ");
        log_out_hex(response.buffer, dwWritten);


    }
    timestamped_printf("[PipeWriteThread]: Exiting\n"); print_pipe_state(hPipe);
    return 0;
}

DWORD WINAPI FrontendPipeManagerThread(LPVOID lpParam){
    ThreadInfo* info = (ThreadInfo*)lpParam;
    int thread_id = info->thread_id;
    char* thread_name = info->name;

    timestamped_printf("[%s]: thread created, thread_id=%d\n", thread_name, thread_id); 

    HANDLE hPipeRead, hPipeWrite;
    BOOL fConnectedRead = FALSE, fConnectedWrite = FALSE;

    InitializeCriticalSection(&write_queue_lock);
    InitializeConditionVariable(&writeQueueNotEmpty);

    while (1) {
        hPipeRead = CreateNamedPipe(
            PIPE_NAME_READ,
            PIPE_ACCESS_INBOUND,
            PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_WAIT,
            PIPE_UNLIMITED_INSTANCES,
            BUFFER_SIZE,
            BUFFER_SIZE,
            0,
            NULL);

        hPipeWrite = CreateNamedPipe(
            PIPE_NAME_WRITE,
            PIPE_ACCESS_OUTBOUND,
            PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_WAIT,
            PIPE_UNLIMITED_INSTANCES,
            BUFFER_SIZE,
            BUFFER_SIZE,
            0,
            NULL);

        if (hPipeRead == INVALID_HANDLE_VALUE || hPipeWrite == INVALID_HANDLE_VALUE) {
            timestamped_printf("[%s]: CreatePipeName failed, code=%d.\n", thread_name, GetLastError()); 
            return 1;
        }

        timestamped_printf("[%s]: Waiting for frontend connection...\n", thread_name); 
        fConnectedRead = ConnectNamedPipe(hPipeRead, NULL) ? TRUE : (GetLastError() == ERROR_PIPE_CONNECTED);
        fConnectedWrite = ConnectNamedPipe(hPipeWrite, NULL) ? TRUE : (GetLastError() == ERROR_PIPE_CONNECTED);

        if (!fConnectedRead || !fConnectedWrite) {
            timestamped_printf("[%s]: ConnectNamedPipe failed, code=%d.\n", thread_name, GetLastError());
            CloseHandle(hPipeRead);
            CloseHandle(hPipeWrite);
            return 1;
        }

        timestamped_printf("[%s]: Connection Successful\n", thread_name);

        // Create read and write threads
        shutdownWriteThread = FALSE;
        shutdownReadThread = FALSE;
        HANDLE hReadThread = CreateThread(NULL, 0, PipeReadThread, &hPipeRead, 0, NULL);
        if (hReadThread == NULL) {
            timestamped_printf("[%s]: Error creating read thread: code=%d\n", thread_name, GetLastError());
            CloseHandle(hPipeRead);
            CloseHandle(hPipeWrite);
            continue;
        }

        HANDLE hWriteThread = CreateThread(NULL, 0, PipeWriteThread, &hPipeWrite, 0, NULL);
        if (hWriteThread == NULL) {
            timestamped_printf("[%s]: Error creating write thread: code=%d\n", thread_name, GetLastError());
            CloseHandle(hReadThread);
            CloseHandle(hPipeRead);
            CloseHandle(hPipeWrite);
            continue;
        }

        WaitForSingleObject(hReadThread, INFINITE);
        WaitForSingleObject(hWriteThread, INFINITE);

        CloseHandle(hReadThread);
        CloseHandle(hWriteThread);
        CloseHandle(hPipeRead);
        CloseHandle(hPipeWrite);
    }

    DeleteCriticalSection(&write_queue_lock);
    return 0;
}

// Example usage of the timestamped_printf function to print the state of the pipe
// Print pipe state in a readable format



BOOL print_pipe = FALSE; // global for printing pipe
/* Debugging function
*/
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

