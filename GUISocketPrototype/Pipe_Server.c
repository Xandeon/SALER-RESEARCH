
// CHATGPT example

#include <windows.h>
#include <stdio.h>

#define BUFFER_SIZE 1024
#define PIPE_NAME "\\\\.\\pipe\\SocketPipe"

int main() {
    HANDLE hPipe;
    char buffer[BUFFER_SIZE];
    DWORD dwRead, dwWritten;

    hPipe = CreateNamedPipe(
        PIPE_NAME,             // pipe name
        PIPE_ACCESS_DUPLEX,    // read/write access
        PIPE_TYPE_MESSAGE |    // message-type pipe
        PIPE_READMODE_MESSAGE |// message-read mode
        PIPE_WAIT,             // blocking mode
        PIPE_UNLIMITED_INSTANCES, // max. instances
        BUFFER_SIZE,           // output buffer size
        BUFFER_SIZE,           // input buffer size
        0,                     // client time-out
        NULL);                 // default security attribute

    if (hPipe == INVALID_HANDLE_VALUE) {
        printf("CreateNamedPipe failed, GLE=%d.\n", GetLastError());
        return 1;
    }

    printf("Waiting for client connection...\n");
    BOOL fConnected = ConnectNamedPipe(hPipe, NULL) ?
                      TRUE : (GetLastError() == ERROR_PIPE_CONNECTED);

    if (!fConnected) {
        printf("ConnectNamedPipe failed, GLE=%d.\n", GetLastError());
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
                printf("ReadFile failed, GLE=%d.\n", GetLastError());
            }
            break;
        }

        buffer[dwRead] = '\0';
        printf("Received: %s\n", buffer);

        // Process command and prepare response
        const char *response = "RESPONSE_FROM_BACKEND";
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

    CloseHandle(hPipe);
    return 0;
}