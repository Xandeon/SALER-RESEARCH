
// this is just a stub file to fix the system not building without this library

#ifndef SERIALLIB_STUB_H
#define SERIALLIB_STUB_H

#define SERIAL_SUCCESS 0

// Define serial_read_error structure with necessary fields
typedef struct {
    int port;
    int actual;
    int expected;
    int bytes_in_recv_buf;
    int size_recv_buf;
    int status;  // This field represents the status of the read operation
    int is_hardware_overrun; // Additional fields required by the error structure
    int is_software_overrun; // Additional fields required by the error structure
} serial_read_error_t;

#endif /* SERIALLIB_STUB_H */