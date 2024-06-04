

#ifndef TIMESTAMP_PRINT_H
#define TIMESTAMP_PRINT_H

void init_timestamp(int use_microsec, int include_dt);
void timestamped_printf(const char *format, ...);
char* get_timestamp();

#endif // TIMESTAMP_PRINT_H