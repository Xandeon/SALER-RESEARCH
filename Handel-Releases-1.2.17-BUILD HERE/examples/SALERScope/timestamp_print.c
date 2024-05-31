

/*
    Customized print statement to help with logging. 

*/

#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <stdarg.h>

void timestamped_printf(const char *format, ...) {
    va_list args;
    char buffer[1024];
    time_t now;
    struct tm *timeinfo;
    char timestamp[20];

    time(&now);
    timeinfo = localtime(&now);
    strftime(timestamp, sizeof(timestamp), "%Y-%m-%d %H:%M:%S", timeinfo);

    va_start(args, format);
    vsnprintf(buffer, sizeof(buffer), format, args);
    va_end(args);

    printf("%s: %s", timestamp, buffer);
}