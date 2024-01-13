
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Test File to read buffers
*/

/* Updates:
 ------------------------------- 1/12/2024 -------------------------- File Created
    filled a buffer with a scuffed header
*/


// Standard C libraries
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <Windows.h>

// XIA Libraries
#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"

#include "md_generic.h"     //used for logging by XIA libraries

#include "stj_buffers.h"

// SALER Libraries
#include "color_console.h"  // Custom library for changing console output colors
#include "error_messager.h" // Custom error message library

char* loadIniFile(const char *filePath);
static int CHECK_ERROR(int status);
static int ParseBuffer(unsigned long *buffer, size_t buffer_len);
static void ASSERT(int ok, const char *key);
static void ConvertBuffer(unsigned long n_bytes, unsigned long *data, unsigned short *parsed);
static int WriteBuffer(char buf, unsigned long *buffer, size_t buffer_len);


int main(int argc, char *argv[]){

    //read args and ini file
    if (argc < 2){
        printf("no .ini file provided, Usage: %s [.ini]\n", argv[0]);
        return 1;
    }
    
    char *input_config = argv[1];
    char *ini = loadIniFile(input_config);

    if (ini != NULL){
        printf("ini path : %s\n", ini);

        //do stuff with ini

        int status;

        //Set up Logging
        printf("Setting the log output ... ");
        status = xiaSetLogLevel(MD_WARNING);
        CHECK_ERROR(status);
        status = xiaSetLogOutput("read_buffer_for_noise.log");
        CHECK_ERROR(status);
        printf("Success\n");

        //initialize the system
        printf("Initializing the Handel ... ");
        status = xiaInit(ini);
        CHECK_ERROR(status);
        printf("Success\n");

        //start the hardware
        printf("Starting the Hardware ... ");
        status = xiaStartSystem();
        CHECK_ERROR(status);
        printf("Success\n");


        //configure for list mode acquisition
        int detChan = 0; 
        double mappingMode = 3.0; // list mode
        double listModeVariant = 2.0; // variant
        double trigger_threshold = 0.01;
        double num_map_pixels = 10.0;
        double num_map_pixels_per_buffer = 1.0;


        printf("Configuring detChan %d for test run:\n", detChan);
        printf("Mapping Mode set to %lf ... ", mappingMode);
        status = xiaSetAcquisitionValues(detChan, "mapping_mode", &mappingMode);
        CHECK_ERROR(status);
        printf("Success\n");

        printf("List Mode Variant set to %lf ... ", listModeVariant);
        status = xiaSetAcquisitionValues(detChan, "list_mode_variant", &listModeVariant);
        CHECK_ERROR(status);
        printf("Success\n");

        printf("Setting num_map_pixels to %lf ...", num_map_pixels);
        status = xiaSetAcquisitionValues(detChan, "num_map_pixels", &num_map_pixels);
        CHECK_ERROR(status);
        printf("Success\n");

        printf("Setting num_map_pixels_per_buffer to %lf ...", num_map_pixels_per_buffer);
        status = xiaSetAcquisitionValues(detChan, "num_map_pixels_per_buffer", &num_map_pixels_per_buffer);
        CHECK_ERROR(status);
        printf("Success\n");

        printf("trigger_threshold set to %lf ... ", trigger_threshold);
        status = xiaSetAcquisitionValues(detChan, "trigger_threshold", &trigger_threshold);
        CHECK_ERROR(status);
        printf("Success\n");



        //apply configuration to firmware
        printf("Applying configuration settings to firmware ... ");
        int none = 0;
        status = xiaBoardOperation(detChan, "apply", &none); 
        printf("Success\n");


        printf("Starting Test Run ... ");
        status = xiaStartRun(detChan, 0);
        CHECK_ERROR(status);
        printf("Success\n");

        unsigned long run_active = 0;
        unsigned short buffer_full_a = 0;
        unsigned long list_buffer_len_a = 0;
        unsigned long current_pixel = 0;
        double input_count_rate = 0.0;
        int wait = 0;
        int milliseconds = 1000;
        while(wait < 60){
            status = xiaGetRunData(detChan, "run_active", &run_active);
            CHECK_ERROR(status);
            printf("run_active: %lu\n", run_active);

            status = xiaGetRunData(detChan, "buffer_full_a", &buffer_full_a); //use to break out of loop
            CHECK_ERROR(status);
            printf("\tbuffer_full_a: %hu\n", buffer_full_a);

            status = xiaGetRunData(detChan, "list_buffer_len_a", &list_buffer_len_a);
            CHECK_ERROR(status);
            printf("\tlist_buffer_len_a: %lu\n", list_buffer_len_a);

            status = xiaGetRunData(detChan, "current_pixel", &current_pixel);
            CHECK_ERROR(status);
            printf("\tcurrent_pixel: %lu\n", current_pixel);

            status = xiaGetRunData(detChan, "input_count_rate", &input_count_rate);
            CHECK_ERROR(status);
            printf("\tinput_count_rate: %lf\n", input_count_rate);


            Sleep(milliseconds);
            wait++;
        }

        printf("Stopping the test run ... ");
        status = xiaStopRun(detChan);
        CHECK_ERROR(status);
        printf("Success\n");


        //attempt to see if anything is in the buffer
        printf("Attempting to read buffer a ... \n");
        status = xiaGetRunData(detChan, "list_buffer_len_a", &list_buffer_len_a);
        CHECK_ERROR(status);
        printf("list_buffer_len_a: %lu\n", list_buffer_len_a);

        printf("Allocating list mode buffer, length = %lu.\n", list_buffer_len_a);
        unsigned long *buffer = (unsigned long *)malloc(list_buffer_len_a * sizeof(unsigned long));

        if (!buffer) {
            /* Error allocating memory */
            exit(1);
        }

        printf("Copying Buffer ... ");
        status = xiaGetRunData(detChan, "buffer_a", buffer);
        CHECK_ERROR(status);
        printf("Success\n");

        
        printf("Writing Buffer to binary File ... ");
        status = WriteBuffer('a', buffer, list_buffer_len_a);
        CHECK_ERROR(status);
        printf("Success\n");


        printf("Parsing Buffer ... ");
        status = ParseBuffer(buffer, list_buffer_len_a);
        CHECK_ERROR(status);
        printf("Success\n");


        free(buffer);
        free(ini);
        
        printf("Cleaning up Handel\n");
        xiaExit();
    }

    return 0;
}


static int CHECK_ERROR(int status){
  
    const char* errorMessage;

    if(status != XIA_SUCCESS){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        printf("Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
        exit(1);
    }

    return 0;

}


char* loadIniFile(const char *filePath) {
    if (GetFileAttributes(filePath) != INVALID_FILE_ATTRIBUTES) {
        printf("%s is a valid file path and can be accessed.\n", filePath);
    } else {
        printf("%s is not a valid file path or you don't have permission to access it.\n", filePath);
        return NULL;
    }

    size_t iniPathLen = strlen(filePath);
    char *ini = (char *)malloc(iniPathLen + 1);
    if (ini == NULL) {
        printf("Memory allocation failed for configuration file path.\n");
        return NULL;
    }
    strcpy(ini, filePath);

    return ini;
}


// Parses the STJ PMT list mode buffer specification.
static int ParseBuffer(unsigned long *buffer, size_t buffer_len){
    
    struct pmt_buffer *pmt;
    struct header *header;
    unsigned long buffer_number;
    
    union event_record *event;
    struct event_record_base *stamp;
    unsigned long long event_number, event_time;
    unsigned long i, j;

    /* If the structs are defined right, we can just cast the buffer and
     * access named fields.
     */
    pmt = (struct pmt_buffer *)buffer;
    header = &pmt->header;
    
    /* access to header fields */
    ASSERT(header->tag0 == 0x55AA, "tag0");
    ASSERT(header->tag1 == 0xAA55, "tag1");
    ASSERT(header->header_size == 256, "header size");
    ASSERT(sizeof(struct header) == 256, "header struct size");
    ASSERT(header->list_mode_variant >= AnodeVariant && header->list_mode_variant <= PMTAllVariant, "header list mode variant");
    ASSERT(header->words_per_event == 272, "words per event");
    ASSERT(buffer_len == MAKE_WORD32(header->total_words) + header->header_size,
           "buffer_len/total_words");
    ASSERT(buffer_len - header->header_size == header->words_per_event * header->events,
           "buffer_len/words_per_event*events");
    
    buffer_number = MAKE_WORD32(header->buffer_number);

    /* If the header looks good, proceed to loop through the event records. */
    for (i = 0; i < header->events; i++) {
        event = &pmt->events[i];

        /* Since both event record types start with a common base, we can cast to that
         * to get the time stamp and event ID.
         */
        stamp = (struct event_record_base *)event;
        
        event_number = MAKE_WORD64(stamp->event_id);

        /* 64-bit value in 320ns units */
        event_time = MAKE_WORD64(stamp->time);

        ASSERT(stamp->tag == 0xEEEE, "event tag");

        /* Access specific event record types once we have parsed the base fields
         * and know the type. Depending on the firmware version, the variant may
         * be specifically 10 or 11, or erroneously 16 for all events.
         */
        if (stamp->list_mode_variant == DynodeVariant) {
            /* access to event->dynode.multiplicity, mask1, mask2 */

            for (j = 0;
                 j < sizeof(event->dynode.energy) / sizeof(event->dynode.energy[0]);
                 j++) {
                /* 32 dynode energy values in event->dynode.energy[j] */
            }
        } else if (stamp->list_mode_variant == AnodeVariant ||
                   stamp->list_mode_variant == PMTAllVariant) {
            for (j = 0;
                 j < sizeof(event->anode.energy) / sizeof(event->anode.energy[0]);
                 j++) {
                /* 256 anode energy values in event->anode.energy[j] */
            }
        } else {
            ASSERT(0, "event record list mode variant");
        }
    }

    return XIA_SUCCESS;
}


static void ASSERT(int ok, const char *key)
{
    if (!ok) {
        printf("failed check: %s\n", key);
        exit(3);
    }
}

/** Writes the buffer to a binary file in the same format as ProSpect (16-bit words).
 */
static int WriteBuffer(char buf, unsigned long *buffer, size_t buffer_len)
{
    unsigned short *parsed;
    size_t source_bytes = buffer_len * sizeof(unsigned long);
    size_t parsed_bytes = buffer_len * sizeof(unsigned short);
    FILE *f;
    char file_string[100];
    
    parsed = malloc(parsed_bytes);
    if (!parsed) {
        exit(1);
    }
    
    ConvertBuffer(source_bytes, buffer, parsed);

    /* This sample overwrites buffer_a.bin and buffer_b.bin. The user may
     * restructure to use a shared file handle to stitch a single file for all
     * buffers in the run.
     */
    sprintf(file_string, "buffer_%c.bin", buf);

    f = fopen(file_string, "wb");

    if (!f) {
        exit(2);
    }
    
    fwrite(parsed, parsed_bytes, 1, f);
    fclose(f);

    return XIA_SUCCESS;
}


/** Converts a list mode buffer to unsigned short as ProSpect does for writing
 * binary files. The mapping data is expected as unsigned longs, of which we
 * will pick off only the lower 16-bits.
 */
static void ConvertBuffer(unsigned long n_bytes, unsigned long *data, unsigned short *parsed)
{
    unsigned long i;
    unsigned long j;

    unsigned short *us_data    = NULL;


    us_data   = (unsigned short *)data;
  
    for (i = 0, j = 0; i < (n_bytes / 2); i += 2, j++) {
        parsed[j] = us_data[i];
    }
}