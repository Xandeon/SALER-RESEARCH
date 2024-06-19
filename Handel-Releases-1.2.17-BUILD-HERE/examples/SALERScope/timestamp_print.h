

#ifndef TIMESTAMP_PRINT_H
#define TIMESTAMP_PRINT_H

#include <stdlib.h>
#include "commands.pb-c.h"

#define MAX_HEX_PRINT 512

void init_timestamp(int use_microsec, int include_dt);
void timestamped_printf(const char *format, ...);
char* get_timestamp();
void log_out_hex(const uint8_t *data, size_t len);
 

#endif // TIMESTAMP_PRINT_H