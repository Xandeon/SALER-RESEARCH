

/*
    Customized print statement to help with logging. 
    - todo add actual file logging

*/

#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <stdarg.h>
#include <windows.h>
#include "commands.pb-c.h"
#include "timestamp_print.h"
#include "color_console.h"

// TODO include critical section for printing so that print output doesnt get all jank

// Global variables to toggle microsecond precision and date inclusion
int use_microseconds = 0;
int include_date = 1;

CRITICAL_SECTION print_cs;
CRITICAL_SECTION long_print_cs;

// Initialization function to set the toggles
void init_timestamp(int use_microsec, int include_dt) {
    InitializeCriticalSection(&print_cs);
    InitializeCriticalSection(&long_print_cs);
    use_microseconds = use_microsec;
    include_date = include_dt;
}

// Function to print the timestamped message
void timestamped_printf(const char *format, ...) {
    va_list args;
    char buffer[1024];
    SYSTEMTIME st;
    FILETIME ft;
    ULARGE_INTEGER uli;
    char timestamp[40];

    GetSystemTimeAsFileTime(&ft);
    uli.u.LowPart = ft.dwLowDateTime;
    uli.u.HighPart = ft.dwHighDateTime;

    // Convert FILETIME to SYSTEMTIME for human-readable format
    FileTimeToSystemTime(&ft, &st);

    if (include_date) {
        if (use_microseconds) {
            snprintf(timestamp, sizeof(timestamp), "%04d-%02d-%02d %02d:%02d:%02d.%06llu",
                     st.wYear, st.wMonth, st.wDay,
                     st.wHour, st.wMinute, st.wSecond,
                     (uli.QuadPart % 10000000) / 10); // Extract microseconds
        } else {
            snprintf(timestamp, sizeof(timestamp), "%04d-%02d-%02d %02d:%02d:%02d",
                     st.wYear, st.wMonth, st.wDay,
                     st.wHour, st.wMinute, st.wSecond);
        }
    } else {
        if (use_microseconds) {
            snprintf(timestamp, sizeof(timestamp), "%02d:%02d:%02d.%06llu",
                     st.wHour, st.wMinute, st.wSecond,
                     (uli.QuadPart % 10000000) / 10); // Extract microseconds
        } else {
            snprintf(timestamp, sizeof(timestamp), "%02d:%02d:%02d",
                     st.wHour, st.wMinute, st.wSecond);
        }
    }

    va_start(args, format);
    vsnprintf(buffer, sizeof(buffer), format, args);
    va_end(args);
    EnterCriticalSection(&long_print_cs);
    printf("%s: %s", timestamp, buffer);
    fflush(stdout);
    LeaveCriticalSection(&long_print_cs);
}


/*
    this is used for creating filenames
*/
char* get_timestamp() {
    SYSTEMTIME st;
    FILETIME ft;
    char *timestamp = (char*)malloc(40 * sizeof(char)); // Allocate memory for the timestamp string

    GetSystemTimeAsFileTime(&ft);

    // Convert FILETIME to SYSTEMTIME for human-readable format
    FileTimeToSystemTime(&ft, &st);

    snprintf(timestamp, 40, "%04d-%02d-%02d_%02d.%02d.%02d",
             st.wYear, st.wMonth, st.wDay,
             st.wHour, st.wMinute, st.wSecond);

    return timestamp;
}

/* good for printing protobuf messages in hex
*/
void log_out_hex(const uint8_t *data, size_t len){

    EnterCriticalSection(&long_print_cs);
    
    if(len > MAX_HEX_PRINT){
        printf(" HEX String longer than %d bytes\n", MAX_HEX_PRINT);
        LeaveCriticalSection(&long_print_cs);
        return;
    }

    for (int i = 0; i < len; ++i) {
        printf("%02x", data[i]);
    }
    printf("\n");

    fflush(stdout);

    LeaveCriticalSection(&long_print_cs);
}


//enters a critical section to ensure the whole thing is printed, for buffers
void PrintBufferHex(const unsigned char* data, unsigned long len, char* caller){
    
    EnterCriticalSection(&long_print_cs);

    setConsoleColor(CMD_COLOR_YELLOW);

    printf("\nBuffer Info @ [%s] -----------------------------------\n", caller);
    fflush(stdout);

    unsigned long range;
    if(len > MAX_HEX_PRINT){
        range = MAX_HEX_PRINT;
    }else{
        range = len;
    }

    printf("-   Buffer size (bytes): %lu, shown(%lu)\n", len, range);
    fflush(stdout);

    printf("-   Data (hex):\n");
    fflush(stdout);

    setConsoleColor(CMD_COLOR_BLUE);
    for (unsigned long i = 0; i < range; ++i) {

        if(data[i] == 0){
            setConsoleColor(CMD_COLOR_BLUE);
        }else{
            setConsoleColor(CMD_COLOR_MAGENTA);
        }

        printf("%02x ", data[i]);
        if ((i + 1) % 16 == 0) { // print a new line every 16 values
            printf("\n");
            fflush(stdout);
        }
    }

    setConsoleColor(CMD_COLOR_BLUE);
    if(len > MAX_HEX_PRINT){
        printf("...\n");
    }else{
        printf("\n");
    }
    fflush(stdout);

    setConsoleColor(CMD_COLOR_YELLOW);

    printf("---------------------------------------------------------\n");
    fflush(stdout);

    setConsoleColor(CMD_COLOR_RESET);

    LeaveCriticalSection(&long_print_cs);
}




/*
    main

*/

// int main(){

//     // Initialize with microseconds precision
//     init_timestamp(1);
//     timestamped_printf("This is a test message with microsecond precision.\n");

//     // Initialize without microseconds precision
//     init_timestamp(0);
//     timestamped_printf("This is a test message without microsecond precision.\n");


// }



/*
    old version: (no microsecond precision)

*/
// void timestamped_printf(const char *format, ...) {
//     va_list args;
//     char buffer[1024];
//     time_t now;
//     struct tm *timeinfo;
//     char timestamp[20];

//     time(&now);
//     timeinfo = localtime(&now);
//     strftime(timestamp, sizeof(timestamp), "%Y-%m-%d %H:%M:%S", timeinfo);

//     va_start(args, format);
//     vsnprintf(buffer, sizeof(buffer), format, args);
//     va_end(args);

//     printf("%s: %s", timestamp, buffer);
// }
