
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#include "frontend_pipe_manager.h" 
#include "handel_api_queue.h"
#include "tasks.h"
#include "timestamp_print.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tasks.h"
#include "task_decoder.h"
#include "commands.pb-c.h"
#include "color_console.h"

CRITICAL_SECTION write_queue_lock;
CONDITION_VARIABLE writeQueueNotEmpty;

WriteQueueItem writeQueue[MAX_WRITE_QUEUE_SIZE];
int writeQueueTaskCount = 0;
BOOL shutdownWriteThread = FALSE;
BOOL shutdownReadThread = FALSE;

/* helper function to dymanically size responses, ensures not data corruption in memory
*/
void allocate_write_queue_item(WriteQueueItem* item, size_t length) {
    item->buffer = (uint8_t*)malloc(length);
    if (item->buffer == NULL) {
        fprintf(stderr, "Memory allocation failed\n");
        exit(EXIT_FAILURE);
    }
    item->length = length;
}

void queue_pipe_write(const uint8_t* response, size_t length) {
    EnterCriticalSection(&write_queue_lock);

    while (writeQueueTaskCount == MAX_WRITE_QUEUE_SIZE) {
        SleepConditionVariableCS(&writeQueueNotEmpty, &write_queue_lock, INFINITE);
    }

    allocate_write_queue_item(&writeQueue[writeQueueTaskCount], length);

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
    uint8_t buffer[BUFFER_SIZE];
    DWORD dwRead;
    BOOL fSuccess = TRUE;

    timestamped_printf("[PipeReadThread]: setup successful. waiting for pipe buffer\n"); 

    while (!shutdownReadThread) {

        // ------------------------------------------ read the in pipe ----------------------------------------------------
        fSuccess = ReadFile(hPipe, buffer, BUFFER_SIZE, &dwRead, NULL);

        if (!fSuccess || dwRead == 0) {
            if (GetLastError() == ERROR_BROKEN_PIPE || dwRead == 0) {
                timestamped_printf("[PipeReadThread]: Frontend disconnected.\n"); 
                shutdownWriteThread = TRUE;
                WakeConditionVariable(&writeQueueNotEmpty);
                break;
            } else {
                timestamped_printf("[PipeReadThread]: ReadFile failed, code=%d.\n", GetLastError()); 
                shutdownWriteThread = TRUE;
                WakeConditionVariable(&writeQueueNotEmpty);
                break;
            }
        }


        //Strip carriage return characters (0d in front of command hex)
        // char clean_buffer[BUFFER_SIZE];
        // int clean_index = 0;
        // for (DWORD i = 0; i < dwRead; ++i) {
        //     if (buffer[i] != '\r') {
        //         clean_buffer[clean_index++] = buffer[i];
        //     }
        // }

        // Log the received data
        timestamped_printf("[PipeReadThread]: Received data (hex): ");
        log_out_hex(buffer, dwRead);

        // Decode protocol buffers command
        process_command(buffer, dwRead); 
        
    }
    timestamped_printf("[PipeReadThread]: Exiting\n"); 
    return 0;
}

DWORD WINAPI PipeWriteThread(LPVOID lpParam) {
    HANDLE hPipe = *(HANDLE*)lpParam;
    DWORD dwWritten;
    BOOL fSuccess = TRUE;

    // ----------------------------------- modify the console mode ------------------

    // Get the console input handle
    HANDLE hConsoleInput = GetStdHandle(STD_INPUT_HANDLE);

    // If the handle is valid, set the console mode
    if (hConsoleInput != INVALID_HANDLE_VALUE) {
        DWORD mode;
        GetConsoleMode(hConsoleInput, &mode);
        mode &= ~ENABLE_LINE_INPUT; // Disable ENABLE_LINE_INPUT
        SetConsoleMode(hConsoleInput, mode);
    }



    timestamped_printf("[PipeWriteThread]: setup successful. waiting for write queue\n"); 

    while (!shutdownWriteThread) {

        // ----------------------------------------- operate the write queue ---------------------------------------
        EnterCriticalSection(&write_queue_lock);

        while (writeQueueTaskCount == 0 && !shutdownWriteThread) {
            timestamped_printf("[PipeWriteThread]: sleeping\n");
            SleepConditionVariableCS(&writeQueueNotEmpty, &write_queue_lock, INFINITE);
        }

        if (shutdownWriteThread) {
            LeaveCriticalSection(&write_queue_lock);
            break;
        }
        timestamped_printf("[PipeWriteThread]: waking up to perform write task\n"); 

        WriteQueueItem response = writeQueue[0];
        memmove(writeQueue, writeQueue + 1, sizeof(writeQueue[0]) * (writeQueueTaskCount - 1));
        writeQueueTaskCount--;

        LeaveCriticalSection(&write_queue_lock);

        // ------------------------------------------ write to pipe ------------------------------------------------
        
        // chunking handler
        if(response.length > BUFFER_SIZE){

            timestamped_printf("[PipeWriteThread]: response length (bytes): %d\n", response.length);
            int num_chunks = (response.length / BUFFER_SIZE) + 1;
            int last_chunk_size = response.length % BUFFER_SIZE;
            timestamped_printf("[PipeWriteThread]: pipe buffer size is: %d, required chunks: %d\n", BUFFER_SIZE, num_chunks);

            uint8_t chunk_buffer[BUFFER_SIZE];
            size_t chunk_length = BUFFER_SIZE;
            int i, j, k;
            for(i = 0; i < num_chunks; i++){
                //build chunk
                chunk_length = (i == num_chunks - 1) ? last_chunk_size : BUFFER_SIZE;
                for(j = (i * BUFFER_SIZE), k = 0; k < chunk_length; j++, k++){
                    chunk_buffer[k] = response.buffer[j];     
                }

                //dynamic sleep until safe to write the pipe again
                while(!IsPipeBufferEmpty(hPipe)){
                    Sleep(10);
                }

                //send chunk
                fSuccess = WriteFile(hPipe, chunk_buffer, chunk_length, &dwWritten, NULL);

                if (!fSuccess || dwWritten == 0 || dwWritten != chunk_length) {
                    timestamped_printf("[PipeWriteThread]: WriteFile failed in chunking logic, code=%d.\n", GetLastError());
                    shutdownWriteThread = TRUE;
                    break;
                }
                timestamped_printf("[PipeWriteThread]: Sent data (chunk %d of %d) (total bytes: %d) (hex): ", i + 1, num_chunks, j);
                log_out_hex(chunk_buffer, chunk_length);

            }
            
        }else{
            fSuccess = WriteFile(hPipe, response.buffer, response.length, &dwWritten, NULL);

            if (!fSuccess || dwWritten == 0) {
                timestamped_printf("[PipeWriteThread]: WriteFile failed, code=%d.\n", GetLastError()); 
                break;
            }

            timestamped_printf("[PipeWriteThread]: Sent data (hex): ");
            log_out_hex(response.buffer, dwWritten);
        }
        free(response.buffer);
        setConsoleColor(CMD_COLOR_RESET);

    }
    timestamped_printf("[PipeWriteThread]: Exiting\n"); 
    return 0;
}


/* Function to check if the pipe buffer is empty
*/ 
BOOL IsPipeBufferEmpty(HANDLE hPipe) {
    DWORD bytesAvailable = 0;
    BOOL result = PeekNamedPipe(hPipe, NULL, 0, NULL, &bytesAvailable, NULL);
    
    if (!result) {
        DWORD error = GetLastError();
        timestamped_printf("[IsPipeBufferEmpty]: PeekNamedPipe failed, error code=%d.\n", error);
        return FALSE;  // Or handle the error as needed
    }
    
    timestamped_printf("[IsPipeBufferEmpty]: Bytes available: %d\n", bytesAvailable);
    return bytesAvailable == 0;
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
            PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_WAIT,
            PIPE_UNLIMITED_INSTANCES,
            BUFFER_SIZE,
            BUFFER_SIZE,
            0,
            NULL);

        hPipeWrite = CreateNamedPipe(
            PIPE_NAME_WRITE,
            PIPE_ACCESS_DUPLEX,
            PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_WAIT,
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




