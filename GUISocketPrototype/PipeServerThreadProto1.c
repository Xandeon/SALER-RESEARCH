
// Benjamin Waters | CSM SALER Research | 5/27/2024

/*
    The goal is to have a thread that is responsible for the communication with the frontend through a pipe.
    - this should be able to queue tasks or subroutines from the to be determined task/subroutine structure
    - it should be able to provide the front end with error messages.

    - a text file containing names of tasks and subroutines that is loaded by both the frontend and backend
      pipe manager would be nice.

*/

#include <windows.h>
#include <stdio.h>

#define BUFFER_SIZE 1024
#define PIPE_NAME   "\\\\.\\pipe\\SocketPipe"


int main(void){     // needs to eventually be in the form of a function to be initialized on a thread

    HANDLE hPipe;
    char buffer[BUFFER_SIZE];
    DWORD dwRead, dwWritten;

    hPipe = CreateNamedPipe(
        PIPE_NAME,
        PIPE_ACCESS_DUPLEX,     //rw
        PIPE_TYPE_MESSAGE | 
        PIPE_READMODE_MESSAGE |     
        PIPE_WAIT,                  //blocking mode
        PIPE_UNLIMITED_INSTANCES,
        BUFFER_SIZE,        // out buffer
        BUFFER_SIZE,        // in buffer
        0,
        NULL    
    );

    if (hPipe == INVALID_HANDLE_VALUE){
        printf("CreatePipeName failed, code=%d.\n", GetLastError());
        return 1;   // go to error cleaning
    }

    printf("Waiting for client connection...\n");
    BOOL fConnected = ConnectNamedPipe(hPipe, NULL) ?
                      TRUE : (GetLastError() == ERROR_PIPE_CONNECTED);

    if (!fConnected) {
        printf("ConnectNamedPipe failed, code=%d.\n", GetLastError());
        CloseHandle(hPipe);
        return 1;
    }

    printf("Client connected, waiting for messages...\n");
    while (1) {
        BOOL fSuccess = ReadFile(
            hPipe,        // handle to pipe
            buffer,       // buffer to receive data
            BUFFER_SIZE,  // size of buffer
            &dwRead,      // number of bytes read
            NULL);        // not overlapped I/O

        if (!fSuccess || dwRead == 0) {
            if (GetLastError() == ERROR_BROKEN_PIPE) {
                printf("Client disconnected.\n");
            } else {
                printf("ReadFile failed, code=%d.\n", GetLastError());
            }
            break;
        }

        buffer[dwRead] = '\0';  // add the null terminator
        printf("Received: %s\n", buffer);

        // Process command and prepare response

        //encode json

        char response[50] = "RESPONSE_FROM_BACKEND";

        sprintf(response, "RECIEVED COMMAND: %s", buffer);


        fSuccess = WriteFile(
            hPipe,        // handle to pipe
            response,     // buffer to write from
            strlen(response), // number of bytes to write
            &dwWritten,   // number of bytes written
            NULL);        // not overlapped I/O

        if (!fSuccess || dwWritten == 0) {
            printf("WriteFile failed, GLE=%d.\n", GetLastError());
            break;
        }
    }




    return 0;
}






// psuedo code:



/*

    - setup pipe
    
    while(run) // run is some variable from outside
        - connect client to pipe / retry connection
        while(1) // while connected:
            read(message)
            parsed = decode(message) ---- > need special message handling, like a stop for loops
            prepare_task(parsed, task*)
            queue(task*)
            

            i need to stop trying to think about all of this before just writing the damn code
    


*/
















