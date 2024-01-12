
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Test File to read buffers
*/

/* Updates:
 ------------------------------- 1/12/2024 -------------------------- File Created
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

// SALER Libraries
#include "color_console.h"  // Custom library for changing console output colors
#include "error_messager.h" // Custom error message library

char* loadIniFile(const char *filePath);
static int CHECK_ERROR(int status);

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


        //attempt to see if anythin is in the buffer
        printf("Attempting to read buffer a ... \n");
        status = xiaGetRunData(detChan, "list_buffer_len_a", &list_buffer_len_a);
        CHECK_ERROR(status);
        printf("list_buffer_len_a: %lu", list_buffer_len_a);

        free(ini);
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
