
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Functions for Command Line Interface
*/


/* TODO
    - refactor error checking --- CHECK_ERROR = 1 if error
    - add quickstart function in new branch
    - make all functions work for any amount of detected channel
        -halfway done:  traceall
    NOT GOING TO HAPPEN - add subroutine for mplcursor in python plotting scripts to allow users to click to enlarge plots in subplot arrays
    DONE - Fix issue with ending bias scans too early 
    - shorten all default help strings to 80 chars to fit default cmd
    DONE - add traceall function, make sure to sync all traces
    - rewrite ADC trace function
        - adjust the offset in the new version
    - 
    -refactor all functions to have an internal version and a CLI wrapper version
    -improve modularity for CLI
        -functionalize the input validation for trace functions
    -todo put all the functionality of get_trace, trace_all, and trace_cont under the same scope. 
        -of course this will improve the modularity but also the file size, and DRY violations
*/


// Standard C libraries
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <Windows.h>
#include <time.h>
#include <stdint.h>

// XIA Libraries
#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"
#include "md_generic.h"     //used for logging by XIA libraries

// SALER Libraries
#include "color_console.h"  // Custom library for changing console output colors
#include "error_messager.h" // Custom error message library
#include "CLI_funcs.h"

/*Prints generic help string or looks up a functions usage
*/
void helpBasic(const struct Command* comms, int numCommands){
    printf("\nAll commands: --------------------------------------------------------------------------- \n\n");

    for (int i = 0; i < numCommands; i++) {
        printf("\t-> %s\t\t  |  \t%s\n", comms[i].name, comms[i].description);
    }

    //notes for user
    setConsoleColor(CMD_COLOR_GREEN);
    printf("\nNotes: ---------------------------------------------------------------------------------- \n");
    printf("\n -Commands that don't take parameters won't throw errors if given paramters.\n");
    printf("\n -If traces are only showing noise (without STJ's) make sure you enable the pulser using command: 'pulser on'\n");
    setConsoleColor(CMD_COLOR_RESET);

    printf("\n----------------------------------------------------------------------------------------- \n");
    return;
}

void printProgramState(const struct ProgramState* runState){

    printf("hardware_init = %d\n", runState->hardware_init);
    printf("hardware_started = %d\n", runState->hardware_started);
    printf("ini_path = %s\n", runState->ini_path);    
    printf("pulse_setting = %d\n", runState->pulser_setting);
    printf("stj_relay_setting = %d\n", runState->stj_relay_setting);

    return;
}

/* Function that prints a buffering bar
*/
void printBufferingBar(int width, int percent, const char* message){ 
    printf("%s [", message);
    int pos = width * percent / 100;
    for (int i = 0; i < width; i++) {
        if (i < pos)
            printf("=");
        else if (i == pos)
            printf(">");
        else
            printf(" ");
    }
    printf("] %d%%\r", percent);
    fflush(stdout);
}

/* hides the cursor to avoid buffer bar flashing
*/
void setCursorVisibility(int isVisible) {
    CONSOLE_CURSOR_INFO cursorInfo;
    HANDLE hConsoleOutput = GetStdHandle(STD_OUTPUT_HANDLE);

    // Get the current cursor information
    GetConsoleCursorInfo(hConsoleOutput, &cursorInfo);

    // Set cursor visibility based on the provided argument
    cursorInfo.bVisible = (isVisible != 0);

    // Apply the new cursor information
    SetConsoleCursorInfo(hConsoleOutput, &cursorInfo);
}

/* Finds and runs the users command if it exists. 
*/
int findAndRunCommand(const char** tokens,const struct Command* comms, int numCommands, struct ProgramState* runState){

    int foundCommand = 0;
    int count = 0;

    // hidden dev commands: ------------------------------------------------------------------------------

    // shows the program state struct
    if(strcmp(tokens[0], "pstate") == 0){                   //pstate hidden command
        printProgramState(runState);
        return 0;
    }

    //  'help' and 'exit' are special commands ----------------------------------------------------------------------
    if(strcmp(tokens[0], "exit") == 0){
        
        if(runState->hardware_init == 1){
            xiaExit();
        }
        
        return 2;   //return 2 to exit the program
    } else if(strcmp(tokens[0], "help") == 0){
        if (tokens[1] == NULL){
            helpBasic(comms , numCommands);
        }else{
            //handler for 'help [command]' usage
            //look for command
            foundCommand = 0;

            for(int i = 0; i < numCommands; i++){
                if(strcmp(tokens[1], comms[i].name) == 0 && !foundCommand){
                    printf("%s\n", comms[i].helpString); 
                    foundCommand = 1;
                }
            }

            if(foundCommand != 1){
                printf("Symbol \"%s\" not found\n", tokens[1]);
                return 1; // return 1 if command was not recognized
            }
        }
        return 0;
    }

    //look for non-special command --------------------------------------------------------------------------------------
    foundCommand = 0;

    for(int i = 0; i < numCommands; i++){
        if(strcmp(tokens[0], comms[i].name) == 0 && !foundCommand){

            foundCommand = 1;
            if (comms[i].format == NULL){
                comms[i].function(runState);
                break;
            }
            
            if(tokens[1] != NULL){
                // Step one: make sure number of inputs matches the expected number
                count = 0;
                int j = 1;
                do{
                    count++;
                    j++;
                }while(tokens[j] != NULL);
                
                //notify user if invalid
                if(count < comms[i].numVars){
                    printf("Not Enough inputs to run %s\n", comms[i].name);
                    printf("%s", comms[i].helpString);
                    return 1;
                }else if(count > comms[i].numVars){
                    printf("To many inputs to run %s\n", comms[i].name);
                    printf("%s", comms[i].helpString);
                    return 1;
                }
                
                // maybe do prepassing validation step? 
                // step three: if all validation passes, pass tokens to the function. the functions handle variable casting internally 

                comms[i].function(tokens, runState);

            }else{
                //null inputs when calling a command with parameters
                printf("Not Enough inputs to run %s\n", comms[i].name);
                printf("%s", comms[i].helpString);
                return 1;
            }

        }
    }

    if(foundCommand != 1){
        fprintf(stderr, "Symbol \"%s\" not found\n", tokens[0]);
        return 1; // return 1 if command was not recognized
    }

    return 0;
}

/* Test Command
*/
void testComm(void){
    printf("Test Command-----------------------------------\n\n");
    //put functions here for fast testing

    printf("\n\n-----------------------------------------------\n");
    return;
}

/* Command that simply does nothing
*/
void doNothing(void){
    return;
}

/*Takes user input, provide by fgets() and returns the tokens in an array
*/
char** parse_input_string(const char* input){
    
    // Tokenize the input
    char delimiter[] = " ,\n";                                      // delimeters for splitting up input
    char** tokens = malloc(sizeof(char*) * CLI_MAX_INPUT_TOKENS );   // stores tokens from input
    
    if (tokens == NULL){
        fprintf(stderr, "Memory allocation failed for command. Please try again or restart the program\n");
        return NULL;
    }
    
    char* token = strtok(input, delimiter);
    int tokenCount = 0;     

    while (token != NULL && tokenCount < CLI_MAX_INPUT_TOKENS){
        tokens[tokenCount] = strdup(token);
        tokenCount++;
        token = strtok(NULL, delimiter);
    }

    tokens[tokenCount] = NULL; // Add a NULL pointer to indicate the end of tokens

    return tokens;
}


/* Loads ini file
    checks if the filepath is valid, and has read access
    "ini" must be freed outside of this function
*/ 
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


// Function to write an array of unsigned longs to a file with each number on a new line
// THIS IMPLEMENTATION IS ONLY FOR "unsigned long" VALUE TYPE
int writeADCToFile(const char *filename, const unsigned long *array, size_t length) {
    // Open the file for writing
    FILE *file = fopen(filename, "w");
    
    // Check if the file was successfully opened
    if (file == NULL) {
        perror("Error opening file");
        return 1; // Return an error code
    }

    // Write each number on a new line
    for (size_t i = 0; i < length; i++) {
        fprintf(file, "%lu\n", array[i]);
    }

    // Close the file
    fclose(file);

    return 0; 
}

/*Basic Error Checking Function, DOES NOT STOP PROGRAM
    Checks status code and outputs error message
    status:     code returned by XIA functions. 0 = success
*/
int CHECK_ERROR(int status){
  
    const char* errorMessage;

    if(status != 0){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        printf("Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
        return 1;
    }

    return 0;

}

/*Basic Error Checking Function, This should only be used for things that can cause fatal crashes.
    Checks status code and outputs error message
    status:     code returned by XIA functions. 0 = success
*/
int CHECK_ERROR_KILL(int status){
  
    const char* errorMessage;

    if(status != 0){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        printf("FATAL: Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
        exit(1);
    }

    return 0;

}


// XIA Handel API Calling functions ----------------------------------------------------------------------------------


/* Sets up Handel Logging output
   Initializes Handel
*/
int initialize_system(const char** tokens, struct ProgramState* runState){ // format = {"%s"}, numVars = 1

    // Load provide ini file path
    char input_config[CLI_MAX_INI_PATH];
    strcpy(input_config, tokens[1]); 
    char *ini = loadIniFile(input_config);
    
    int substatus = 0;

    //initialize the XIA system
    if (ini != NULL){

        //Set up Logging
        printf("Setting the log output ... ");
        substatus = CHECK_ERROR(xiaSetLogLevel(MD_DEBUG));
        if(substatus != 0){return 1;}
        substatus = CHECK_ERROR(xiaSetLogOutput("CLI_mpx-32d.log"));
        if(substatus != 0){return 1;}
        printf("Success\n");

        //initialize the system
        printf("Initializing Handel ... ");
        substatus = CHECK_ERROR(xiaInit(ini));
        if(substatus != 0){return 1;}
        printf("Success\n");

        //update the program state
        runState->ini_path = ini;    // this way ini can be freed outside of this function
        runState->hardware_init = 1;

    }

    return 0;
}


/* starts the XIA Hardware
*/
int start_hardware(struct ProgramState* runState){

    //make sure that handel is initialized
    if(runState->hardware_init == 0){
        printf("The system had not been initialized, run 'init' before 'start'\n");
        return 1;
    }

    int substatus;

    //start the hardware
    printf("Starting the Hardware ... ");
    substatus = CHECK_ERROR(xiaStartSystem());
    if(substatus != 0){return 1;}
    printf("Success\n");

    //initialize params of interest to off
    if(CHECK_ERROR(xiaSetParameter(-1, "PULSERENA", 0x0)) == 1){return 1;}
    if(CHECK_ERROR(xiaSetParameter(-1, "AMRELAY", 0x0)) == 1){return 1;}

    //update program state
    runState->hardware_started = 1;
    runState->pulser_setting = 0;
    runState->stj_relay_setting = 0;

    return 0;
}


/* Do a adc run and save to a file
*/
int get_trace(char** tokens, struct ProgramState* runState){ // format = {"%d", "%s", "%lf", "%lf", "%s"}

    // CLI usage: gettrace [channel#] [trace_type] [?] [tracewait] [save_file_path.txt] 
    // [channel#]     : -1 for all channels, 0-31 for a specific channel (need to check for up to 128 chans)
    /* [trace_type]   : a valid trace type:
                -adc_trace
                -adc_average
                -fast_filter
                -baseline_samples
                -baseline_average
                -subtracted_baseline_samples
                -scaled_baseline_samples
                -variance
                -raw_energy
                -subtracted_raw_energy
                -scaled_energy
                // May in the future limit this to things we actually use
       [?] - literally unknown, no documentation, overrides to zero
       [tracewait] - nanoseconds, min = 0,
    */
    // [save_file_path.txt] : storage location. Will overwrite existing files

    // Validate system is initialized and started
    if(validate_runstate(runState) != 0){return 1;}


    // variable initialization
    int detChan = 0; // default to channel zero
    // trace types
    const int numTypes = 11;
    const char* traces[11] = {
        "adc_trace",
        "adc_average",
        "fast_filter",
        "baseline_samples",
        "baseline_average",
        "subtracted_baseline_samples",
        "scaled_baseline_samples",
        "variance",
        "raw_energy",
        "subtracted_raw_energy",
        "scaled_energy"
    };
    char* trace_type = NULL;

    //Input Validation ----------------------------------------------------------------------------

    if(sscanf(tokens[1], "%d", &detChan) != 1){
        printf("channel#: %s is not an integer. Please enter and integer value -1 or 0 to 31\n", tokens[1]);
        return 1;
    }

    if(!(detChan == -1 || (detChan >= 0 && detChan <= CLI_NUM_CHANNELS - 1))){
        printf("channel#: %d is not in range -1 to 31. Please enter and integer value -1 or 0 - 31\n", detChan);
        return 1;
    }

    int trace_found = 0;
    for(int i = 0; i < numTypes; i++){
        if(strcmp(tokens[2], traces[i]) == 0){
            trace_type = traces[i];
            trace_found = 1;
            break;
        }
    }

    if(trace_found != 1){
        printf("trace_type: %s is not a valid trace type\n", tokens[2]);
        printf("valid trace_types: \n");
        for(int i = 0; i < numTypes; i++){
            printf(" - %s\n", traces[i]);
        }
        return 1;
    }

    //Validate "info inputs" -- TODO needs min-max range
    
    double info[2] = {0.0, 1000.0 * 150}; // defaults

    if(sscanf(tokens[3], "%lf", &info[0]) != 1){
        printf("channel#: %s is not a valid float\n", tokens[3]);
        return 1;
    }

    if(sscanf(tokens[4], "%lf", &info[1]) != 1){
        printf("channel#: %s is not a valid float\n", tokens[4]);
        return 1;
    }

    //validate user specified filepath
    char outpath[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath, tokens[5]);
    if(validate_outpath(outpath) != 0){return 1;}

    // Run and save the trace ------------------------------------------------------------------------------------

    printf("Running ---> detChan: %d, trace_type: %s ... ", detChan, trace_type);

    //xia funcs
    unsigned long adcLen = 0;
    unsigned long *adc = NULL;

    if(CHECK_ERROR(xiaDoSpecialRun(detChan, trace_type, &info)) == 1){return 1;} //do the run
    if(CHECK_ERROR(xiaGetSpecialRunData(detChan, "adc_trace_length", &adcLen)) == 1){return 1;} //get the trace length
    adc = (unsigned long *)malloc(adcLen * sizeof(unsigned long));
    if(adc==NULL){printf("Failed to allocate memory for ADC trace\n"); return 1;};  
    if(CHECK_ERROR(xiaGetSpecialRunData(detChan, "adc_trace", (void *) adc)) == 1){return 1;} // get the trace into an array

    //Save the output
    int write_success = 0;
    write_success = writeADCToFile(outpath, adc, adcLen);
    if(write_success != 0){
        printf("Failed to write adc to txt file\n");
        return 1;
    }
            
    printf("Success \n"); 

    free(adc); // free the adc for now. Later on this will need to be stored in a channel info struct
    
    return 0;
}

/* turns the pulser on and off. On our setup the jumper pin has been set to extern so we can
 test with an arbitrary waveform generator.
*/
int set_pulser(char** tokens, struct ProgramState* runState){
    // format = {"%s"}

    // Validate system is initialized and started
    if(validate_runstate(runState) != 0){return 1;}

    //validate input
    char input[10];
    int update_value = 0;
    strcpy(input, tokens[1]);

    if(strcmp(input, "on") == 0){
        if(runState->pulser_setting == 1){
            printf("The pulser is already enabled\n");
            return 1;
        }
        update_value = 1;
    }else if(strcmp(input, "off") == 0){
        if(runState->pulser_setting == 0){
            printf("The pulser is already disabled\n");
            return 1;
        }
        update_value = 0;
    }else{
        printf("input %s invalid, use [on/off]\n", input);
        return 1;
    }

    int substatus = 0;
    printf("Attempting to update pulser setting to %s... ", input);
    substatus = xiaSetParameter(-1, "PULSERENA", update_value);
    CHECK_ERROR(substatus);
    if(substatus != 0){
        return 1;
    }
    printf("SUCCESS\n");
    runState->pulser_setting = update_value;


    return 0;
}

/* turns the STJ Relay on and off. 
    on: should be used when STJ's are actually plugged into the circuit
    off: should be used to pass through a resistor for testing purposes
*/
int set_relay(char** tokens, struct ProgramState* runState){

    // format = {"%s"}

    // Validate system is initialized and started
    if(validate_runstate(runState) != 0){return 1;}

    //validate input
    char input[10];
    int update_value = 0;
    strcpy(input, tokens[1]);

    if(strcmp(input, "on") == 0){
        if(runState->stj_relay_setting == 1){
            printf("The STJ relay is already enabled\n");
            return 1;
        }
        update_value = 1;
    }else if(strcmp(input, "off") == 0){
        if(runState->stj_relay_setting == 0){
            printf("The STJ relay is already disabled\n");
            return 1;
        }
        update_value = 0;
    }else{
        printf("input %s invalid, use [on/off]\n", input);
        return 1;
    }

    int substatus = 0;
    printf("Attempting to update relay setting to %s... ", input);
    substatus = xiaSetParameter(-1, "AMRELAY", update_value);
    CHECK_ERROR(substatus);
    if(substatus != 0){
        return 1;
    }
    printf("SUCCESS\n");
    runState->stj_relay_setting = update_value;

    return 0;
}

/* Do a bias scan and save to a file
*/
int get_bias_scan(char** tokens, struct ProgramState* runState){
    // format = {"%d", "%s"} // [channel -1 or 0-31] [save_filename]

    // Validate system is initialized and started
    if(validate_runstate(runState) != 0){return 1;}

    // Validate inputs -------------------------------------------------------------------------------------------

    // Validate Channel input
    int detChan = 0;
    if(sscanf(tokens[1], "%d", &detChan) != 1){
        printf("channel#: %s is not an integer. Please enter and integer value -1 or 0 to 31\n", tokens[1]);
        return 1;
    }

    if(!(detChan == -1 || (detChan >= 0 && detChan <= CLI_NUM_CHANNELS - 1))){
        printf("channel#: %d is not in range -1 to 31. Please enter and integer value -1 or 0 - 31\n", detChan);
        return 1;
    }

    //Validate file path
    char outpath[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath, tokens[2]);
    if(validate_outpath(outpath) != 0){return 1;}
   
    // XIA Funcs ------------------------------------------------------------------------------------------------

    //do the bias scan TODO pass these vals from user
    printf("Performing bias scan on channel %d:\n", detChan);
    if(run_bias_scan(detChan, -1000.0, 500.0, 4.0, 25.0, 0) == 1){return 1;}

    //read output
    unsigned long biasLen = 0;
    unsigned long *biasScan = NULL;

    if(CHECK_ERROR(xiaGetSpecialRunData(detChan, "bias_scan_trace_length", &biasLen)) == 1){return 1;} //get the bias scan length
    biasScan = (unsigned long *)malloc(biasLen * sizeof(unsigned long));
    if(biasScan==NULL){printf("Failed to allocate memory for Bias Scan trace\n"); return 1;};     //TODO fix memory safety issue with this process
    if(CHECK_ERROR(xiaGetSpecialRunData(detChan, "bias_scan_trace", (void *) biasScan)) == 1){return 1;} // get the bias trace into an array


    // Save output
    int write_success = 0;
    write_success = writeADCToFile(outpath, biasScan, biasLen);
    if(write_success != 0){
        printf("Failed to write adc to txt file\n");
        return 1;
    }

    printf("Success\n");

    free(biasScan);
    return 0;
}


/* Function that runs a fast scan on all channels. This can be used to see shorts and other defects quickly
   This function scans each channel one by one to not cause interference to get the best output
   TODO create function that just blasts all channels simultaneously
*/
int performance_scan(char** tokens, struct ProgramState* runState){

    // Validate system is initialized and started
    if(validate_runstate(runState) != 0){return 1;}

    // Validate user specified file path
    char outpath[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath, tokens[1]);
    if(validate_outpath(outpath) != 0){return 1;}

    // Loop over all channels and scan 

    char message[16] = "";
    for(int detChan = 0; detChan < 32; detChan++){
        if(run_bias_scan(detChan, -1000.0, 250.0, 8.0, 1.0, 0) == 1){return 1;}    
    }

    // Dynamically allocate space for traces (we only need one maybe)
    // and save traces to unscaled file

    //read output
    unsigned long biasLen = 0;
    if(CHECK_ERROR(xiaGetSpecialRunData(0, "bias_scan_trace_length", &biasLen)) == 1){return 1;} //get the bias scan length
    
    unsigned long** biasScans = (unsigned long **)malloc(32 * sizeof(unsigned long*));
    if(biasScans==NULL){printf("Failed to allocate memory for Bias Scan traces\n"); return 1;};     
    
    for(int i = 0; i < 32; i++){
        biasScans[i] = (unsigned long *)malloc(biasLen * sizeof(unsigned long));
        if(biasScans[i]==NULL){
            printf("Failed to allocate memory for Bias Scan traces\n"); 
            // Free previously allocated memory
            for (int j = 0; j < i; j++) {
                free(biasScans[j]);
            }
            free(biasScans);
            return 1;
        }
        if(CHECK_ERROR(xiaGetSpecialRunData(i, "bias_scan_trace", (void *) biasScans[i])) == 1){ // get the bias trace into an array
            // Free previously allocated memory TODO use gotos during refactor so we dont duplicate
            for (int j = 0; j < i; j++) {
                free(biasScans[j]);
            }
            free(biasScans);
            return 1;
        } // get the bias trace into an array
    }

    // Save to file --------------------------------------------------------------------------------------------
    // each column is a trace with the column number corresponding to the channel

    // Open the file for writing
    FILE *file = fopen(outpath, "w");
    
    // Check if the file was successfully opened
    if (file == NULL) {
        perror("Error opening file");
        return 1; // Return an error code
    }

    // Write output
    for (size_t i = 0; i < biasLen; i++) {
        for(size_t j = 0; j < 32; j++){
            fprintf(file, "%lu,", biasScans[j][i]);
        }    
        fprintf(file, "\n");
    }

    // Close the file
    fclose(file);

    // Free allocated memory  -------------------------------------------------------------------------

    for(int k = 0; k < 32; k++){
        free(biasScans[k]);
    }
    free(biasScans);

    printf("Performance Scan Completed Successfully\n");

    return 0;
}

/* Validates if the system is turned on
 this should be used in CLI wrapper functions not the more internal functions
*/
int validate_runstate(struct ProgramState* runState){

    if(runState->hardware_init == 0){
        printf("The system had not been initialized, run 'init' first\n");
        return 1;
    }

    //make sure that hardware is started
    if(runState->hardware_started == 0){
        printf("The hardware has not been started, run 'start' first\n");
        return 1;
    }

    return 0;
}

/* Validates the output file path provided by the user and prompts to overwrite or not
*/
int validate_outpath(const char* outpath){
    
    char choice;
    DWORD fileAttributes = GetFileAttributesA(outpath);

    if (fileAttributes != INVALID_FILE_ATTRIBUTES && !(fileAttributes & FILE_ATTRIBUTE_DIRECTORY)) {
        // File exists and is not a directory
        printf("File %s already exists. Do you want to overwrite? [y/n]>", outpath);        // TODO evaluate overwrite crash?
        
        
        if(scanf("%c%*c", &choice) != 1){
            printf("Invalid choice input. Please try again.\n");
            return 1;
        }else{
            if(choice == 'y' || choice == 'Y'){

                printf("Overwriting output file: %s\n", outpath); // TODO delete files longer than the new output
                
                if (!DeleteFileA(outpath)) {
                    printf("Failed to remove existing file. Overwrite aborted.\n");
                    return 1;
                }

            }else if(choice == 'n' || choice == 'N'){
                printf("Please try again with new filename choice\n");
                return 1;
            }else{
                printf("Invalid choice input. Please try again.\n");
                return 1;
            }
        }

    } else {
        // File doesn't exist or is a directory
        printf("Creating new output file: %s\n", outpath);
    }

    return 0;
}


/* internal run bias scan function. This will run in any environment and will be included
internally to any function that runs bias scans

    detChan = channel to scan
    bias_scan_start_offset       microvolts
    bias_scan_steps               # 
    bias_scan_step_size          microvolts
    bias_scan_wait_time          milliseconds

    in general the bias_scan_steps * bias_scan_step_size = |bias_scan_start_offset| * 2, for symmetric scans
    wait time governs how long in between steps. This allows the sensor to settle

    relay must be on to go through STJ, relay must be off to go through resistor
*/
int run_bias_scan(const int detChan, const double bias_scan_start_offset, const double bias_scan_steps, 
                            const double bias_scan_step_size, const double bias_scan_wait_time, const int verbose)
{   

    // TODO short input validation

    if(verbose==1){
        printf("Running Bias Scan on Channel %d\n", detChan);
        printf("Setting Aquisition Values: \n\t-start offset: %.2f\n\t-scan steps: %.2f\n\t-step size: %.2f\n\t-wait time: %.2f\n",
                                        bias_scan_start_offset, bias_scan_steps, bias_scan_step_size, bias_scan_wait_time);
    }
    
    if(CHECK_ERROR(xiaDoSpecialRun(detChan, "end_bias_scan", (void*)NULL)) == 1){return 1;} //stop the run in case one is active 
    //TODO do this automatically whenever something fails in thie function

    //Set Aquisition Values HOTFIX, TODO Get user input in biasscan funtion    
    //if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_start_offset", &bias_scan_start_offset))==1){return 1;}
    //if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_steps", &bias_scan_steps))==1){return 1;}
    //if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_step_size", &bias_scan_step_size))==1){return 1;}
    //if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_wait_time", &bias_scan_wait_time))==1){return 1;}

    //start the run
    double est_runtime = bias_scan_wait_time * bias_scan_steps * 10e-4;

    if(verbose==1){printf("Starting bias scan, Estimated Runtime: %.2f seconds\n", est_runtime);}
    if(CHECK_ERROR(xiaDoSpecialRun(detChan, "begin_bias_scan", (void*)NULL)) == 1){return 1;}
    
    // poll the system waiting for the bias scan to finish or reach timeout condition

    LARGE_INTEGER frequency;
    LARGE_INTEGER start_time, end_time;
    double elapsed_time = 0;
    unsigned long run_active = 0;
    double progress_ratio = 0;
    int est_progress = 0;
    char progress_bar_msg[256] = "";

    QueryPerformanceFrequency(&frequency); // gets TPS
    QueryPerformanceCounter(&start_time);  // gets counter value

    setCursorVisibility(0); // hide cursor to fix flashing

    //run_active = 5 when running a bias scan and 4 when it ends
    while(run_active != 4){
        if(CHECK_ERROR(xiaGetRunData(detChan, "run_active", &run_active))==1){return 1;}
        QueryPerformanceCounter(&end_time);
        elapsed_time = (double)(end_time.QuadPart - start_time.QuadPart) / frequency.QuadPart;

        //Estimate Progress for progress bar. This will never be a perfect estimation
        progress_ratio = elapsed_time / (est_runtime * 1.5);
        est_progress = (int) 100 * progress_ratio;
        sprintf(progress_bar_msg, "Chan %d, Elapsed Time: %.3f s", detChan, elapsed_time);
        printBufferingBar(40, est_progress, progress_bar_msg);
        
    }
    printf("\n");

    setCursorVisibility(1); // restore cursor
    
    //This line has to run before the channel can be used for anything else. Sets "run_active" = 0
    if(verbose==1){printf("Ending bias scan\n");}
    if(CHECK_ERROR(xiaDoSpecialRun(detChan, "end_bias_scan", (void*)NULL)) == 1){return 1;} //stop the run 
    
    return 0;
}


/* runs a simulataneous trace on all channels
    USAGE: traceall [save_file_path] [sampling_interval] [trace_trigger_enable] [trace_trigger_position]...
                    ...[trigger_gap_time] [trigger_peaking_time] [trigger_threshold] [energy_threshold]
    USER Inputs:
        - [save_file_path]              output path
        For the following use -1 to default.
        - [sampling_interval]           sampling interval in nanoseconds: Default: 500 ns
        - [trace_trigger_enable]        0 or 1                            Default: 1
        - [trace_trigger_position]      0-255 ADC units.                  Default: 50
        - [trigger_gap_time]            microseconds                      Default: 0.0
        - [trigger_peaking_time]        microseconds                      Default: 0.100 us
        - [trigger_threshold]           eV's, 0 disables filter           Default: 0.0
        - [energy_threshold]            eV's                              Default: 100
        
*/
int trace_all(char** tokens, struct ProgramState* runState){    // format = {"%s", "%lf", "%lf", "%lf", "%lf", "%lf", "%lf", "%lf"};

    if(validate_runstate(runState)!=0){return 1;} 
    
    char outpath[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath, tokens[1]);
    if(validate_outpath(outpath)!=0){return 1;}
    
    //set aquisition values --------------------------------------------------------------------------------------------
    // Defaults
    int TRACELEN = 8192;                    // default HOTFIX CHANGE
    double trace_trigger_type = 1.0;        // 0.0 is DISABLED, 1 - fast peak / threshold trigger
    if(CHECK_ERROR(xiaSetAcquisitionValues(-1, "trace_trigger_type", &trace_trigger_type))==1){return 1;}

    char* aquisition_names[7] = {"sampling_interval", "trace_trigger_enable", "trace_trigger_position",
                                 "trigger_gap_time", "trigger_peaking_time", "trigger_threshold", "energy_threshold"}; 
    double aquisition_values[7] = {500.0, 1.0, 50.0, 0.0, 0.100, 0.0, 100.0};   //init to default values
    double aquisition_min[7] = {20.0, 0, 0, 0.0, 0.0, 0.0, 0.0};
    double aquisition_max[7] = {1000000.0, 1, 255.0, 100.0, 100.0, 100000.0, 100000.0}; 

    int token_offset = 2;
    double temp_value = 0;
    for(int l = 0; l < 7; l++){
        if(strcmp(tokens[l+token_offset], "-1") != 0){
            if(sscanf(tokens[l+token_offset], "%lf", &temp_value) != 1){
                printf("%s is not a valid value type for %s. Please enter a correct value type.\n"); return 1;
            }
            if(temp_value < aquisition_min[l] || temp_value > aquisition_max[l]){
                printf("%.2f is not in range [%.2f, %.2f] for %s\n", temp_value, aquisition_min[l], aquisition_max[l], aquisition_names[l]); 
                return 1;
            }
            aquisition_values[l] = temp_value;
        
        }
            
        printf("Setting aquisition value '%s' to %.2f \n", aquisition_names[l], aquisition_values[l]);

        if(l > 0){ // this is because the sampling interval is pass into xiaDoSpecialRun()
            if(CHECK_ERROR(xiaSetAcquisitionValues(-1, aquisition_names[l], &aquisition_values[l]))==1){return 1;}
        }

    }

    //TODO understand these. These make triggering work
    if(CHECK_ERROR(xiaSetParameter(0, "TRACELEN", TRACELEN))==1){return 1;} // HOTFIX CHANGE
    if(CHECK_ERROR(xiaSetParameter(0, "TRACEMODE", 0))==1){return 1;}
    if(CHECK_ERROR(xiaSetParameter(0, "TRACENUM", 4))==1){return 1;}
    if(CHECK_ERROR(xiaSetParameter(0, "TRACETRIG", 1))==1){return 1;}
    if(CHECK_ERROR(xiaSetParameter(0, "TRACETYPE", 0))==1){return 1;}       // trace type like 'adc_trace' or 'scaled_energy'
    if(CHECK_ERROR(xiaSetParameter(0, "TRACEWAIT", 4))==1){return 1;}       // not a clue what this does but it works
    if(CHECK_ERROR(xiaSetParameter(0, "TRIGENA", 1))==1){return 1;}         // Trigger enable, seems like it should be tied to trace_trigger_enable
    if(CHECK_ERROR(xiaSetParameter(0, "TRIGGERS", 0))==1){return 1;} 

    double info[2] = {0.0, aquisition_values[0]}; 

    //start the simulataneous run --------------------------------------------------------------------------------------

    unsigned long run_active = 10;
    double offset = 512.0;

    printf("Adjusting Offset to %.2f\n", offset);
    if(CHECK_ERROR(xiaDoSpecialRun(0, "adjust_offsets", &offset)) == 1){printf("crash here\n");return 1;}
    
    while(run_active != 0){
        if(CHECK_ERROR(xiaGetRunData(0, "run_active", &run_active))==1){return 1;}
    }

    printf("Starting Trace Run ... ");
    if(CHECK_ERROR(xiaDoSpecialRun(0, "adc_trace", &info)) == 1){return 1;}
    printf("Success\n");

    //read output into array -------------------------------------------------------------------------------------------

    int numChannels = 32;
    int no_error = 0;
    unsigned long adc_len = 0;
    if(CHECK_ERROR(xiaGetSpecialRunData(0, "adc_trace_length", &adc_len)) == 1){return 1;} //get the trace length
    
    unsigned long** traces = (unsigned long **)malloc(numChannels * sizeof(unsigned long*));

    if(traces==NULL){printf("Failed to allocate memory for traces\n"); goto cleanup;};     
    
    int i = 0; // defined outside for cleanup protocol

    for(i = 0; i < numChannels; i++){
        traces[i] = (unsigned long *)malloc(adc_len * sizeof(unsigned long));
        if(traces[i]==NULL){
            printf("Failed to allocate memory for traces\n"); 
            goto cleanup;
        }
        if(CHECK_ERROR(xiaGetSpecialRunData(i, "adc_trace", (void *) traces[i])) == 1){ // get the trace into the array
            goto cleanup;
        }
    }


    // HOTFIX print these values to config output
    double trigger_gap_time = 0.0;
    double trigger_peaking_time = 0.1;
    double trigger_threshold = 0.0;
    double energy_threshold = 100.0;

    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_gap_time", &trigger_gap_time))==1){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_peaking_time", &trigger_peaking_time))==1){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_threshold", &trigger_threshold))==1){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "energy_threshold", &energy_threshold))==1){return 1;}

    // File Saving ------------------------------------------------------------------------------------------------------

    FILE *file = fopen(outpath, "w");
    
    // Check if the file was successfully opened
    if (file == NULL) {
        perror("Error opening file");
        goto cleanup; // Return an error code
    }

    // TODO write scaling information -- sampling interval

    // Get the current time
    time_t t = time(NULL);
    struct tm *current_time = localtime(&t);
    fprintf(file, "datetime               %s", asctime(current_time));
    fprintf(file, "trace_type             adc_trace\n");
    fprintf(file, "samples                %d\n", TRACELEN);
    fprintf(file, "sampling_interval_ns   %.2f\n", aquisition_values[0]);
    fprintf(file, "ADC_offset             %.2f\n", offset);
    fprintf(file, "trigger_position       %.2f\n", aquisition_values[2]);
    fprintf(file, "trigger_gap_time       %.2f\n", trigger_gap_time);      //HOTFIX 
    fprintf(file, "trigger_peaking_time   %.2f\n", trigger_peaking_time);   //HOTFIX
    fprintf(file, "trigger_threshold      %.2f\n", trigger_threshold);  //HOTFIX
    fprintf(file, "energy_threshold       %.2f\n\n", energy_threshold);   //HOTFIX


    // Write array of traces to output
    for (size_t j = 0; j < numChannels; j++) {
        fprintf(file, (j == numChannels - 1 ? "ch%d\n" : "ch%d,"), j);
    }
    
    for (size_t k = 0; k < adc_len; k++) {
        for(size_t j = 0; j < numChannels; j++){
            fprintf(file, (j == numChannels-1 ? "%lu\n" : "%lu,"), traces[j][k]);
        }    
    }

    // Close the file
    fclose(file);


    // FILE* binfile = fopen("temp_trace.bin", "ab");
    // if (file == NULL) {
    //     perror("Error opening file");
    //     goto cleanup; // Return an error code
    // }
    // write_trace_to_binary(traces, numChannels, TRACELEN, binfile);
    // fclose(binfile);


    no_error = 1;


cleanup:  
    for (int j = 0; j < i; j++) { //frees only channels that have already been malloc'd to avoid undefined behavior
        free(traces[j]);
    }
    free(traces);
 
    return no_error ? 0 : 1;
}

/*Appends 32* traces to a binary file in columns. Each column is 16 bits wide and TRACELEN rows deep. Subsequent trace captures are appended directly after the
    TRACELENth row. Scaling information is written in human readable file.
    -provided file needs to be opened in "ab" mode
    -The output file grows by 262144 bytes or 256 kB per call
    -It is probably reasonable to put about 524.288 MB (2048 pulses) in memory (outside of this function) and do a massive write to reduce disk slowdowns

    *it has been configured to accept an arbitrary number of channels for the 128 channel chips
    TODO Rewrite docs
*/
void write_trace_to_binary(unsigned long** traces, int numChannels, int TRACELEN, FILE* file){
    
    //HOTFIX Changed to tracelen instead of hardcoded 4096
    for (size_t k = 0; k < TRACELEN; k++) {
        for(size_t j = 0; j < numChannels; j++){
            fwrite(&traces[j][k], sizeof(unsigned short), 1, file);
        }    
    }

}


/* This will take traces on all 32 channels and continuously append them to a binary output file

    USAGE: tracecont [conf_file_path.txt] [bin_file_path.bin] [sampling_interval] [trace_trigger_position] [num_traces]
    USER Inputs:
        - [conf_file_path.txt]    output path for configuration/scaling information
        - [bin_file_path.bin]    output path for continuous trace output stream
        
        For the following use -d to default.
        - [sampling_interval]           sampling interval in nanoseconds    Default: 500 ns
        - [trace_trigger_position]      0-255 ADC units.                    Default: 50
        - [num_traces]                  Number of traces to stop after      Default: 1

*/
int continuous_trace_all(char** tokens, struct ProgramState* runState){ // format = {"%s", "%s", "%lf", "%lf", "d"}

    if(validate_runstate(runState)!=0){return 1;} 
    
    // Validate all user inputs ----------------------------------------------------------------------------------------------
    char outpath_info[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath_info, tokens[1]);
    if(validate_outpath(outpath_info)!=0){return 1;}

    char outpath_bin[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath_bin, tokens[2]);
    if(validate_outpath(outpath_bin)!=0){return 1;} // todo fix issues using validate outpath twice

    //todo somehow functionalize this input validation this is redundant, THIS WHOLE THING IS TOO CUSTOM
    char* aquisition_names[2] = {"sampling_interval", "trace_trigger_position"}; 
    double aquisition_values[2] = {500.0, 50.0};   //init to default values
    double aquisition_min[2] = {20.0, 0};
    double aquisition_max[2] = {1000000.0, 255.0};

    int token_offset = 3;
    double temp_value = 0;
    for(int l = 0; l < 2; l++){
        if(strcmp(tokens[l+token_offset], "-1") != 0){
            if(sscanf(tokens[l+token_offset], "%lf", &temp_value) != 1){
                printf("%s is not a valid value type for %s. Please enter a correct value type.\n"); return 1;
            }
            if(temp_value < aquisition_min[l] || temp_value > aquisition_max[l]){
                printf("%.2f is not in range [%.2f, %.2f] for %s\n", temp_value, aquisition_min[l], aquisition_max[l], aquisition_names[l]); 
                return 1;
            }
            aquisition_values[l] = temp_value;
        
        }
            
        printf("Setting aquisition value '%s' to %.2f \n", aquisition_names[l], aquisition_values[l]);

        //todo this is too custom for a funcitonalized version
        if(l > 0){ // this is because the sampling interval is pass into xiaDoSpecialRun()
            if(CHECK_ERROR(xiaSetAcquisitionValues(-1, aquisition_names[l], &aquisition_values[l]))==1){return 1;}
        }

    }
    int TRACELEN = 8192;                    // default HOTFIX CHANGE
    int num_traces = 1; //init to default 1
    if(sscanf(tokens[5], "%d", &num_traces) != 1){
        printf("channel#: %s is not an integer. Please enter a valid integer value \n", tokens[5]);
        return 1;
    }
    
    // Finish setting up  by doing offset adjustment----------------------
    unsigned long run_active = 10;
    double offset = 512.0;

    printf("Adjusting Offset to %.2f\n", offset);
    if(CHECK_ERROR(xiaDoSpecialRun(0, "adjust_offsets", &offset))==1){printf("crash here\n");return 1;}
    
    while(run_active != 0){
        if(CHECK_ERROR(xiaGetRunData(0, "run_active", &run_active))==1){return 1;}
    }

    // write the config file ---------------------------------------------------------------------

    
    // HOTFIX print these values to config output
    double trigger_gap_time = 0.0;
    double trigger_peaking_time = 0.1;
    double trigger_threshold = 0.0;
    double energy_threshold = 100.0;
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_gap_time", &trigger_gap_time))==1){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_peaking_time", &trigger_peaking_time))==1){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_threshold", &trigger_threshold))==1){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "energy_threshold", &energy_threshold))==1){return 1;}

    FILE *file = fopen(outpath_info, "w");
    
    // Check if the file was successfully opened
    if (file == NULL) {
        perror("Error opening file");
        goto cleanup; // Return an error code
    }

    // Get the current time
    fprintf(file, "binary_file            %s\n", outpath_bin);
    time_t t = time(NULL);
    struct tm *current_time = localtime(&t);
    fprintf(file, "datetime               %s", asctime(current_time)); 
    fprintf(file, "binary_file_name       %s\n", outpath_bin);
    fprintf(file, "trace_type             adc_trace\n");
    fprintf(file, "samples_per_trace      %d\n", TRACELEN);
    fprintf(file, "num_traces             %d\n", num_traces);
    fprintf(file, "sampling_interval_ns   %.2f\n", aquisition_values[0]);
    fprintf(file, "ADC_offset             %.2f\n", offset);
    fprintf(file, "trigger_position       %.2f\n", aquisition_values[1]);
    fprintf(file, "trigger_gap_time       %.2f\n", trigger_gap_time);      
    fprintf(file, "trigger_peaking_time   %.2f\n", trigger_peaking_time);   
    fprintf(file, "trigger_threshold      %.2f\n", trigger_threshold);  
    fprintf(file, "energy_threshold       %.2f\n\n", energy_threshold);   
    fprintf(file, "Trace capture times:\n\n");   


    //start the run ------------------------------------------------------ 
    //for now this will only save one trace in memory at a time

    double info[2] = {0.0, aquisition_values[0]}; // need to reset each loop

    int numChannels = 32;
    int no_error = 0;
    int traces_complete = 0;
    int i = 0; // defined outside for cleanup protocol

    //allocate trace memory
    unsigned long** traces = (unsigned long **)malloc(numChannels * sizeof(unsigned long*));
    if(traces==NULL){printf("Failed to allocate memory for traces\n"); goto cleanup;};     
    for(i = 0; i < numChannels; i++){
        traces[i] = (unsigned long *)malloc(TRACELEN * sizeof(unsigned long)); //hotfix change
        if(traces[i]==NULL){
            printf("Failed to allocate memory for traces\n"); 
            goto cleanup;
        }
    }

    FILE* binfile = fopen(outpath_bin, "ab");
    if (file == NULL) {
        perror("Error opening file");
        goto cleanup; // Return an error code
    }


    LARGE_INTEGER start_time;
    LARGE_INTEGER trace_time;
    LARGE_INTEGER memory_time;
    LARGE_INTEGER write_time;
    LARGE_INTEGER frequency;
    double elapsed = 0;
    double total_trace_time = 0;
    double total_memory_time = 0;
    double total_write_time = 0;
    char UTC_timestring[100] = "";

    QueryPerformanceFrequency(&frequency);

    //start the continuous run
    printf("Starting the continuous run to capture %d traces\n", num_traces);
    int safety_max = 2048;
    while(traces_complete < num_traces){

        printf("Trace Capture: %d, ", traces_complete+1);

        // do the trace --------------------------------------------------------------------------------
        QueryPerformanceCounter(&start_time);

        info[0] = 0.0;
        info[1] = aquisition_values[0]; 
        if(CHECK_ERROR(xiaDoSpecialRun(0, "adc_trace", &info)) == 1){goto cleanup;} //do the run;
        get_UTC_time_stamp(UTC_timestring);

        QueryPerformanceCounter(&trace_time);
        elapsed = (double) (trace_time.QuadPart - start_time.QuadPart) / frequency.QuadPart;
        total_trace_time += elapsed; 
        printf("capture time: %.6f, ", elapsed);
        
        //store the trace in memory ---------------------------------------------------------------------

        QueryPerformanceCounter(&start_time);

        //put traces in memory
        for(int f = 0; f < numChannels; f++){
            if(CHECK_ERROR(xiaGetSpecialRunData(f, "adc_trace", (void *) traces[f]))==1){goto cleanup;}
        }

        QueryPerformanceCounter(&memory_time);
        elapsed = (double) (memory_time.QuadPart - start_time.QuadPart) / frequency.QuadPart; 
        total_memory_time += elapsed;

        printf("memory time: %.6f, ", elapsed);

        //write traces to binary output file ------------------------------------------------------------

        QueryPerformanceCounter(&start_time);

        fprintf(file, "%s\n", UTC_timestring);   

        write_trace_to_binary(traces, numChannels, TRACELEN, binfile);

        QueryPerformanceCounter(&write_time);
        elapsed = (double) (write_time.QuadPart - start_time.QuadPart) / frequency.QuadPart; 
        total_write_time += elapsed;

        printf("disk time: %.6f\n", elapsed);

        traces_complete++;
    }

    printf("\nFinal Times: \n\n");
    printf("\t- Average trace capture time:  %.6f s\n", total_trace_time / num_traces);
    printf("\t- Average memory time:         %.6f s\n", total_memory_time / num_traces);
    printf("\t- Average disk time:           %.6f s\n", total_write_time / num_traces);
    printf("\t- Average total time:          %.6f s\n", (total_trace_time + total_memory_time + total_write_time)/num_traces);
    printf("\t- Average Traces/s:            %.6f\n\n", 1 / ((total_trace_time + total_memory_time + total_write_time)/num_traces));


    fclose(binfile);

    fclose(file);

    no_error = 1;

cleanup:  
    for (int j = 0; j < i; j++) { //frees only channels that have already been malloc'd to avoid undefined behavior
        free(traces[j]);
    }
    free(traces);
 
    return no_error ? 0 : 1;
}


/* Sets defaults for trace triggering to work
*/
int set_trigger_defaults(void){

    printf("Initializing Trigger Defaults\n");

    if(CHECK_ERROR(xiaSetParameter(0, "TRACEMODE", 0))==1){return 1;}
    if(CHECK_ERROR(xiaSetParameter(0, "TRACENUM", 4))==1){return 1;}
    if(CHECK_ERROR(xiaSetParameter(0, "TRACETRIG", 1))==1){return 1;}
    if(CHECK_ERROR(xiaSetParameter(0, "TRACETYPE", 0))==1){return 1;}       // trace type like 'adc_trace' or 'scaled_energy'
    if(CHECK_ERROR(xiaSetParameter(0, "TRACEWAIT", 4))==1){return 1;}       // not a clue what this does but it works
    if(CHECK_ERROR(xiaSetParameter(0, "TRIGENA", 1))==1){return 1;}         // Trigger enable, seems like it should be tied to trace_trigger_enable
    if(CHECK_ERROR(xiaSetParameter(0, "TRIGGERS", 0))==1){return 1;} 

    return 0;
}


/* Gets the UTC time with millisecond precision
*/
void get_UTC_time_stamp(char* timestring){

    SYSTEMTIME system_time;
    FILETIME file_time;
    ULONGLONG milliseconds;

    GetSystemTime(&system_time); 
    SystemTimeToFileTime(&system_time, &file_time); 

    // Convert FILETIME to milliseconds
    milliseconds = ((ULONGLONG)file_time.dwHighDateTime << 32) | file_time.dwLowDateTime;
    milliseconds /= 10000; // 100 ns intervals to milliseconds

    int year = system_time.wYear;
    int month = system_time.wMonth;
    int day = system_time.wDay;
    int hour = system_time.wHour;
    int minute = system_time.wMinute;
    int second = system_time.wSecond;
    int millisecond = system_time.wMilliseconds;

    sprintf(timestring, "%04d-%02d-%02d %02d:%02d:%02d.%03d UTC", year, month, day, hour, minute, second, millisecond);

    return;

}


/* CLI Wrapper for dsp dump
*/
int CLI_dsp_dump(struct ProgramState* runState){
    if(validate_runstate(runState)!=0){return 1;}
    dsp_dump();
    return 0;

}


/* dumps the DSP parameters in an unorganized table
*/
int dsp_dump(void){

    int detChan = 0;
    char tempName[50] = "";
    unsigned long numParams = 0;
    unsigned long tempValue = 0;
    unsigned long output_columns = 3;

    printf("DSP Parameters:\n");
    if(CHECK_ERROR(xiaGetNumParams(detChan, &numParams))==1){return 1;}
    for(unsigned long i = 0; i < numParams; i++){
        if(CHECK_ERROR(xiaGetParamName(detChan, i, tempName))==1){return 1;}
        if(CHECK_ERROR(xiaGetParameter(detChan, tempName, &tempValue))==1){return 1;}
        
        if(i % output_columns == 0){
            printf("\n| ");
        }

        printf("%-*s%-*lu 0x%-*x | ", 17, tempName, 7, tempValue, 4, tempValue);
    }
    printf("\n\n");

    return 0;

}







// PROTOTYPING AREA --------------------------------------










/* CLI_trace performs a trace capture task based on user input
    
    - [num_traces] : the number of traces to capture
        - num_traces = 1, Will write a human readable csv and binary file 
        - num_traces > 1, Will write a human readable csv for configuration info and timestamps and binary file of traces
    - [filepath] : the output path for both files. Do not include file extension

    For the following, use -1 to use the default value. 

    - [sampling_interval] : sampling interval in nanoseconds                Default: 20 
    - [samples] : # of samples, also known as TRACELEN                      Default: 8192
    - [trace_trigger_position] : 0-255 ADC units, Recommended: 30 to 50     Default: 50
    - [trigger_threshold] : Not well understood,  Recommended: default      Default: 0 
    - [energy_threshold] : Energy threshold (eV) for Triggering             Default: ~100

*/
int CLI_trace(char** tokens, struct ProgramState* runState){    

    if(validate_runstate(runState)!=0){return 0;}

    // mode setting and file path validation

    int num_traces = 0;
    if(sscanf(tokens[1], "%d", &num_traces) != 1){
        printf("%s is not a valid value type for num_traces. Please enter an integer >= 1.\n", tokens[1]); return 1;
    }

    if(num_traces < 1){    
        printf("bad input: %d, for num_traces. num_traces must be an integer >= 1\n", num_traces); return 1;
    }

    // input validation and casting
    
    char outpath_info[CLI_MAX_FILEPATH_LENGTH] = "dummy";
    char outpath_binary[CLI_MAX_FILEPATH_LENGTH] = "dummy";
    
    sprintf(outpath_info, "%s.csv", tokens[2]);
    if(validate_outpath(outpath_info)!=0){return 1;}

    sprintf(outpath_binary, "%s.bin", tokens[2]);
    if(validate_outpath(outpath_binary)!=0){return 1;}

    printf("Getting ini defaults\n");

    double def_tracelen = 8192; 
    double def_trace_trigger_position = 0;
    double def_trigger_threshold = 0;
    double def_energy_threshold = 0;

    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trace_trigger_position", &def_trace_trigger_position))){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_threshold", &def_trigger_threshold))){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "energy_threshold", &def_energy_threshold))){return 1;}

    char* names[5] = {"sampling_interval", "TRACELEN", "trace_trigger_position", "trigger_threshold", "energy_threshold"};
    char* units[5] = {"nanoseconds", "", "ADC Units (value*16)", "eV", "eV"};
    double default_values[5] = {20.0, def_tracelen, def_trace_trigger_position, def_trigger_threshold, def_energy_threshold};
    double mins[5] = {20.0, 512.0, 0.0, 0.0, 0.0};
    double maxs[5] = {1000000.0, 8192, 255.0, 100000.0, 100000.0};
    double aquisition_values[5] = {0.0, 0.0, 0.0, 0.0, 0.0};

    printf("Validating user inputs\n");
    int i = 0;
    for(i = 0; i < 5; i++){
        if(ValidateUserInput(tokens[i+3], names[i], &aquisition_values[i], default_values[i], mins[i], maxs[i])!=0){return 1;}
    }

    //special validation for samping interval,
    if((int)aquisition_values[0] % 20 != 0){
        printf("sampling_interval must be a multiple of 20 nanoseconds\n"); return 1;
    }

    printf("Using Aquisition Values:\n");
    for(i = 0; i < 5; i++){
        printf(" - %-*s%-*.2f%s\n", 25, names[i], 10, aquisition_values[i], units[i]);
    }

    set_trace_aquisition_values(aquisition_values[1], aquisition_values[2], aquisition_values[3], aquisition_values[4]);

    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_threshold", &aquisition_values[3]))){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "energy_threshold", &aquisition_values[4]))){return 1;}

    printf("trigger_threshold set to %.2f by Handel\n", aquisition_values[3]);
    printf("energy_threshold set to %.2f by Handel\n", aquisition_values[4]);

    set_trigger_defaults();

    // Finish setting up by doing offset adjustment to 512 units
    unsigned long run_active = 10;
    double offset = 512.0;

    printf("Adjusting Offset to %.2f\n", offset);
    if(CHECK_ERROR(xiaDoSpecialRun(0, "adjust_offsets", &offset))==1){printf("There was an issue adjusting the ADC offset.\n");return 1;}
    
    while(run_active != 0){
        if(CHECK_ERROR(xiaGetRunData(0, "run_active", &run_active))==1){return 1;}
    }


    //Allocate memory for traces

    printf("Allocating Memory\n");
    int numChannels = 32; // TODO set dynamically
    int no_error = 1;
    unsigned long** traces = (unsigned long **)malloc(numChannels * sizeof(unsigned long*));
    if(traces==NULL){printf("Failed to allocate memory for traces\n"); goto cleanup;};     
    for(i = 0; i < numChannels; i++){
        traces[i] = (unsigned long *)malloc(aquisition_values[1] * sizeof(unsigned long)); //hotfix change
        if(traces[i]==NULL){
            printf("Failed to allocate memory for traces\n"); 
            goto cleanup;
        }
    }

    // open output files 
    FILE* info_file = fopen(outpath_info, "a");
    
    if (info_file == NULL) {
        perror("Error opening file");
        goto cleanup; 
    }

    FILE* binfile = fopen(outpath_binary, "ab");

    if (binfile == NULL) {
        perror("Error opening file");
        goto cleanup; 
    }

    //write info header ------------------------------------------------------------------------------------

    //get internal info for header
    double trigger_gap_time = 0.0;
    double trigger_peaking_time = 0.1;
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_gap_time", &trigger_gap_time))==1){return 1;}
    if(CHECK_ERROR(xiaGetAcquisitionValues(0, "trigger_peaking_time", &trigger_peaking_time))==1){return 1;}

    fprintf(info_file, "trace_type             adc_trace\n");
    fprintf(info_file, "sampling_interval_ns   %.2f\n", aquisition_values[0]);
    fprintf(info_file, "samples                %d\n", (int)aquisition_values[1]);
    fprintf(info_file, "ADC_offset             %.2f\n", offset);
    fprintf(info_file, "trigger_position       %.2f\n", aquisition_values[2]);
    fprintf(info_file, "trigger_gap_time       %.2f\n", trigger_gap_time);      //HOTFIX 
    fprintf(info_file, "trigger_peaking_time   %.2f\n", trigger_peaking_time);   //HOTFIX
    fprintf(info_file, "trigger_threshold      %.2f\n", aquisition_values[3]);  //HOTFIX
    fprintf(info_file, "energy_threshold       %.2f\n", aquisition_values[4]);   //HOTFIX


    //set up timing variables
    LARGE_INTEGER start_time;
    LARGE_INTEGER trace_time;
    LARGE_INTEGER memory_time;
    LARGE_INTEGER write_time;
    LARGE_INTEGER frequency;
    double elapsed = 0;
    double total_trace_time = 0;
    double total_memory_time = 0;
    double total_write_time = 0;
    char UTC_timestring[100] = "";

    QueryPerformanceFrequency(&frequency);
    
    //main trace loop ----------------------------------------------------------------------------------

    printf("Starting Trace Capture for %d traces\n", num_traces);
    
    double info[2] = {0.0, aquisition_values[0]};
    double TRACELEN = aquisition_values[1];
    for(int traces_complete = 0; traces_complete < num_traces; traces_complete++){

        printf("Trace capture: %d, ", traces_complete+1);

        // do the trace --------------------------------------------------------------------------------
        QueryPerformanceCounter(&start_time);

        if(trace(info)!=0){goto cleanup;}
        get_UTC_time_stamp(UTC_timestring);

        QueryPerformanceCounter(&trace_time);
        elapsed = (double) (trace_time.QuadPart - start_time.QuadPart) / frequency.QuadPart;
        total_trace_time += elapsed; 

        printf("capture time: %.6f, ", elapsed);
        
        //store the trace in memory ---------------------------------------------------------------------

        QueryPerformanceCounter(&start_time);

        //put traces in memory
        for(int f = 0; f < numChannels; f++){
            if(CHECK_ERROR(xiaGetSpecialRunData(f, "adc_trace", (void *) traces[f]))==1){goto cleanup;}
        }

        QueryPerformanceCounter(&memory_time);
        elapsed = (double) (memory_time.QuadPart - start_time.QuadPart) / frequency.QuadPart; 
        total_memory_time += elapsed;

        printf("memory time: %.6f, ", elapsed);

        //write traces to binary output file ------------------------------------------------------------

        QueryPerformanceCounter(&start_time);

        if(num_traces == 1){
            if(append_time_stamp_to_CSV(info_file, UTC_timestring)!=0){goto cleanup;}
            if(append_trace_block_to_CSV(info_file, traces, TRACELEN, numChannels)!=0){goto cleanup;}
            if(append_trace_block_to_binary(binfile, traces, TRACELEN, numChannels)!=0){goto cleanup;}
        }else{

            if(append_time_stamp_to_CSV(info_file, UTC_timestring)!=0){goto cleanup;}
            if(append_trace_block_to_binary(binfile, traces, TRACELEN, numChannels)!=0){goto cleanup;} 
        }

        QueryPerformanceCounter(&write_time);
        elapsed = (double) (write_time.QuadPart - start_time.QuadPart) / frequency.QuadPart; 
        total_write_time += elapsed;

        printf("disk time: %.6f\n", elapsed);
    }
    
    //Print out timing report

    printf("\nFinal Times: \n\n");
    printf("\t- Average trace capture time:  %.6f s\n", total_trace_time / num_traces);
    printf("\t- Average memory time:         %.6f s\n", total_memory_time / num_traces);
    printf("\t- Average disk time:           %.6f s\n", total_write_time / num_traces);
    printf("\t- Average total time:          %.6f s\n", (total_trace_time + total_memory_time + total_write_time)/num_traces);

    if(num_traces > 1){
        printf("\t- Average Traces/s:            %.6f\n\n", 1 / ((total_trace_time + total_memory_time + total_write_time)/num_traces));
    }

    no_error = 0;

cleanup:  

    fclose(info_file);
    fclose(binfile);

    for (int j = 0; j < i; j++) { //frees only channels that have already been malloc'd to avoid undefined behavior
        free(traces[j]);
        traces[j] = NULL;
    }
    free(traces);
    traces = NULL;
 
    return no_error;
}


/* Logic for casting the user input or using the default setting. Assumes that default_value, min, and max, are correctly set
   outside of the function. This works for numeric values
*/
int ValidateUserInput(const char* input, char* name, double* output, double default_value, double min, double max){

    double temp_value = 0.0;
    
    if(strcmp(input, "-1") == 0){
        temp_value = default_value;
    }else{
        if(sscanf(input, "%lf", &temp_value) != 1){
            printf("%s is not a valid value type for %s. Please enter a valid type\n", input, name); 
            return 1;
        }
        if(temp_value < min || temp_value > max){
            printf("%.2f is out of valid range [%.2f, %.2f] for %s\n", temp_value, min, max, name);
            return 1;
        }
    }

    *output = temp_value;
    return 0;

}


/* Assumes correct value/range validation outside, TODO replace with function that takes a list of names and values, to be used anywhere
*/
int set_trace_aquisition_values(double TRACELEN, double trace_trigger_position, double trigger_threshold, double energy_threshold){

    if(CHECK_ERROR(xiaSetParameter(0, "TRACELEN", (unsigned short) TRACELEN))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(0, "trace_trigger_position", &trace_trigger_position))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(0, "trigger_threshold", &trigger_threshold))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(0, "energy_threshold", &energy_threshold))==1){return 1;}

    return 0;
}


/* Assumes correct settings outside, Assumes output will be read immediately after calling
*/
int trace(const double* info){

    double overwrite_info[2];
    overwrite_info[0] = info[0];
    overwrite_info[1] = info[1];
    if(CHECK_ERROR(xiaDoSpecialRun(0, "adc_trace", &overwrite_info)) == 1){return 1;}

    return 0;
}

/* Appends a trace block to the end of a file in human readable csv format. Assumes that the header has been written prior to calling, 
   assumes that trace sizes are consistent across whole file,
*/
int append_trace_block_to_CSV(FILE* file, unsigned long** traces, int TRACELEN, int numChannels){

    int result = 0;
    for (size_t k = 0; k < TRACELEN; k++) {
        for(size_t j = 0; j < numChannels; j++){
            result = fprintf(file, (j == numChannels-1 ? "%lu\n" : "%lu,"), traces[j][k]);

            if(result < 0){
                printf("Error writing to trace to csv/txt output file\n");
                return 1;
            }       
        }    
    }

    return 0;
}

/* Appends a trace block to the end of a binary, this writes the traces continously, in order from chan 0 to numChannels
    each block will be (2 bytes) * (numChannels) * (TRACELEN) bytes long
*/
int append_trace_block_to_binary(FILE* file, unsigned long** traces, int TRACELEN, int numChannels){

    write_trace_to_binary(traces, numChannels, TRACELEN, file);

    return 0;
}

/* Append time stamp to file
*/
int append_time_stamp_to_CSV(FILE* file, char* timestamp){
    int result = 0;
    result = fprintf(file, "%s\n", timestamp);

    if(result < 0){
        printf("Error writing to timestamp to output file\n");
        return 1;
    }     
    return 0;
}






