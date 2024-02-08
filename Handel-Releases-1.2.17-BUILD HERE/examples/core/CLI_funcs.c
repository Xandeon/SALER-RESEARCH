
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Functions for Command Line Interface
*/


/* TODO
    - refactor error checking 
    - add quickstart function in new branch
    - make all functions work for any ammount of detected channel
    - add subroutine for mplcursor in python plotting scripts to allow users to click to enlarge plots in subplot arrays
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
    printf("\n -If traces are only showing noise (without STJ's) make sure you enable the pulser using pulser on\n");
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
                // step three: if all validation passes, pass tokens to the function. the function does the cast itstlef    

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
    printf("test comm working\n");
    return;
}

/* Test command That takes variables from spaghetti code variable passing infrastructure,
DOES NOT WORK, need better variable passing solution but for now we go back to XIA programming
*/
void testCommVars(const char** inputs, struct ProgramState* runState){   // format = {"%d", "%lu", "%s", "%lf"}, numVars = 4
    
    printf("This function is deprecated, Have a nice day\n");
    // // CLI Vars
    // char* format[4] = {"%d", "%lu", "%s", "%lf"}; // a, b, c, d
    // int numVars = 4;

    // // initial input values
    // int a = 0;
    // unsigned long b = 0;
    // char c[CLI_MAX_STRING_LENGTH];
    // double d = 0.0;

    // // format values
    // ConvertedValue type_a = convertValue(inputs[1], format[0]);
    // ConvertedValue type_b = convertValue(inputs[2], format[1]);
    // strcpy(c, inputs[3]); // don't need to convert string to string
    // ConvertedValue type_d = convertValue(inputs[4], format[3]);

    // if(type_a.type != 0){a = type_a.data.intValue;}else{printf("Issue converting input %s to int", inputs[1]);}
    // if(type_b.type != 0){a = type_b.data.intValue;}else{printf("Issue converting input %s to unsigned long", inputs[2]);}
    // if(type_d.type != 0){a = type_a.data.doubleValue;}else{printf("Issue converting input %s to double", inputs[4]);}

    // // Function -----------------------

    // printf("Test Command for dynamic variable to functions\n");
    // printf("a = %d\n", a);
    // printf("b = %lu\n", b);
    // printf("c = %s\n", c);
    // printf("d = %lf\n", d);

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

// DOG SHIT FUNCTION GETTING DEPRICATED
// Function to convert a string to a value based on the format specifier
ConvertedValue convertValue(char* value, char* format) {
    ConvertedValue result;

    if (format[0] == '%' && format[1] != '\0') {
        
        switch (format[1]) {
            case 'c':
                result.type = 1; // Character
                result.data.charValue = value[0];
                break;
            case 'd':
            case 'i':
                result.type = 2; // Signed integer
                result.data.intValue = atoi(value);
                break;
            case 'e':
            case 'E':
            case 'f':
            case 'g':
            case 'G':
                result.type = 3; // Float
                result.data.floatValue = (float)atof(value);
                break;
            case 'h':
                if (format[2] == 'i') {
                    result.type = 4; // Signed integer (short)
                    result.data.intValue = atoi(value);
                } else if (format[2] == 'u') {
                    result.type = 5; // Unsigned Integer (short)
                    result.data.intValue = atoi(value);
                }
                break;
            case 'l':
                if (format[2] == 'f') {
                    result.type = 6; // Double
                    result.data.doubleValue = atof(value);
                } else if (format[2] == 'd' || format[2] == 'i') {
                    result.type = 7; // Long
                    result.data.intValue = atoi(value);
                } else if (format[2] == 'u') {
                    result.type = 8; // Unsigned int or unsigned long
                    result.data.intValue = atoi(value);
                }
                break;
            case 'L':
                if (format[2] == 'f') {
                    result.type = 9; // Long double
                    result.data.doubleValue = atof(value);
                }
                break;
            case 'p':
                result.type = 10; // Pointer
                result.data.intValue = (int)strtol(value, NULL, 16);
                break;
            case 's':
                result.type = 11; // String
                result.data.stringValue = value;
                break;
            case 'u':
                result.type = 12; // Unsigned int
                result.data.intValue = atoi(value);
                break;
            default:
                result.type = 0; // Unsupported type
        }
        
    } else {
        result.type = 0; // Invalid format
    }

    return result;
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


// XIA Calling Commands ----------------------------------------------------------------------------------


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

    // make sure that handel is initialized
    if(runState->hardware_init == 0){
        printf("The system had not been initialized, run 'init' before 'start'\n");
        return 1;
    }

    //make sure that hardware is started
    if(runState->hardware_started == 0){
        printf("The hardware has not been started, run 'start' before running aquistition tasks\n");
        return 1;
    }
    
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
    char outpath[CLI_MAX_FILEPATH_LENGTH];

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

    //validate filepath / see if it will overwite and give warning

    char choice;

    strcpy(outpath, tokens[5]);

    DWORD fileAttributes = GetFileAttributesA(outpath);

    if (fileAttributes != INVALID_FILE_ATTRIBUTES && !(fileAttributes & FILE_ATTRIBUTE_DIRECTORY)) {
        // File exists and is not a directory
        printf("File %s already exists. Do you want to overwrite? [y/n]>", outpath);
        if(scanf("%c", &choice) != 1){
            printf("Invalid choice input. Please try again.\n");
            return 1;
        }else{
            if(choice == 'y' || choice == 'Y'){
                printf("Overwriting output file: %s\n", outpath); // TODO delete files longer than the new output
            }else if(choice == 'n' || choice == 'N'){
                printf("Please input a new filepath for 'trace' command\n");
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

    // make sure that handel is initialized
    if(runState->hardware_init == 0){
        printf("The system had not been initialized, run 'init' first\n");
        return 1;
    }

    //make sure that hardware is started
    if(runState->hardware_started == 0){
        printf("The hardware has not been started, run 'start' first\n");
        return 1;
    }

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

    // make sure that handel is initialized
    if(runState->hardware_init == 0){
        printf("The system had not been initialized, run 'init' first\n");
        return 1;
    }

    //make sure that hardware is started
    if(runState->hardware_started == 0){
        printf("The hardware has not been started, run 'start' first\n");
        return 1;
    }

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

    // make sure that handel is initialized TODO add function that does this
    if(runState->hardware_init == 0){
        printf("The system had not been initialized, run 'init' first\n");
        return 1;
    }

    //make sure that hardware is started
    if(runState->hardware_started == 0){
        printf("The hardware has not been started, run 'start' first\n");
        return 1;
    }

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

    char choice;
    char outpath[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath, tokens[2]);

    DWORD fileAttributes = GetFileAttributesA(outpath);

    if (fileAttributes != INVALID_FILE_ATTRIBUTES && !(fileAttributes & FILE_ATTRIBUTE_DIRECTORY)) {
        // File exists and is not a directory
        printf("File %s already exists. Do you want to overwrite? [y/n]>", outpath);        // TODO Fix overwrite crash
        if(scanf("%c", &choice) != 1){
            printf("Invalid choice input. Please try again.\n");
            return 1;
        }else{
            if(choice == 'y' || choice == 'Y'){
                printf("Overwriting output file: %s\n", outpath); // TODO delete files longer than the new output
            }else if(choice == 'n' || choice == 'N'){
                printf("Please input a new filepath for 'trace' command\n");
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

    // XIA Funcs ------------------------------------------------------------------------------------------------

    printf("Performing bias scan on channel %d:\n", detChan);

    //set aquisition parameters --------------------------------------------------------------------------------
    //these are good parameters for a smooth scan
    double bias_scan_start_offset = -1000.0;
    double bias_scan_steps = 500.0;
    double bias_scan_step_size = 4.000; 
    double bias_scan_wait_time = 25.00;
    if(CHECK_ERROR(xiaSetAcquisitionValues(-1, "bias_scan_start_offset", &bias_scan_start_offset))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(-1, "bias_scan_steps", &bias_scan_steps))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(-1, "bias_scan_step_size", &bias_scan_step_size))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(-1, "bias_scan_wait_time", &bias_scan_wait_time))==1){return 1;}


    //start the run
    if(CHECK_ERROR(xiaDoSpecialRun(detChan, "begin_bias_scan", (void*)NULL)) == 1){return 1;}

    // do buffering bar
    int width = 40;
    DWORD bufferTime = (DWORD)(500 * 25) / 100; //milliseconds // TODO set dynamically
    for(int percent = 0; percent <= 100; percent++){
        printBufferingBar(width, percent, "");
        Sleep(bufferTime);  // Sleep 1% of the total time in ms
    }
    printf("\n");
    // TODO this is causing the biasscans to stop prematurelly. Need a way of accuratly synicing timing or checking if run is done

    //This loop may fix the timing issue but it sucks
    unsigned long run_active = 1; // assume run is already active
    while (run_active == 1)
    {
        if(CHECK_ERROR(xiaGetRunData(detChan, "run_active", &run_active)) == 1){return 1;}
    }
    //TODO this doesnt doo fuck shit
        
    //This line has to run
    if(CHECK_ERROR(xiaDoSpecialRun(detChan, "end_bias_scan", (void*)NULL)) == 1){return 1;} //stop the run
    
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

/* Function that prints a buffering bar
*/
void printBufferingBar(int width, int percent, const char* message) {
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


/* This is the frame to allow the user to change the bias scan run settings
    TODO Finish This function
*/ 
int set_generic_bias_scan_params(char** tokens, struct ProgramState* runState){

    //set aquisition parameters
    int detChan = -1;
    double bias_scan_start_offset = -1000.0;
    double bias_scan_steps = 500.0;
    double bias_scan_step_size = 4.000; 
    double bias_scan_wait_time = 25.00;
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_start_offset", &bias_scan_start_offset))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_steps", &bias_scan_steps))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_step_size", &bias_scan_step_size))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_wait_time", &bias_scan_wait_time))==1){return 1;}

    return 0;
}


/* Function that runs a fast scan on all channels. This can detect shorts or other major issues rapidly to disable the channels
*/
int performance_scan(char** tokens, struct ProgramState* runState){

    // Validate system on TODO refactor -----------------------------------------------------------

    // make sure that handel is initialized TODO add function that does this
    if(runState->hardware_init == 0){
        printf("The system had not been initialized, run 'init' first\n");
        return 1;
    }

    //make sure that hardware is started
    if(runState->hardware_started == 0){
        printf("The hardware has not been started, run 'start' first\n");
        return 1;
    }

    // Validate File path TODO refactor to function ------------------------------------------------------------------

    char choice;
    char outpath[CLI_MAX_FILEPATH_LENGTH];
    strcpy(outpath, tokens[1]);

    DWORD fileAttributes = GetFileAttributesA(outpath);

    if (fileAttributes != INVALID_FILE_ATTRIBUTES && !(fileAttributes & FILE_ATTRIBUTE_DIRECTORY)) {
        // File exists and is not a directory
        printf("File %s already exists. Do you want to overwrite? [y/n]>", outpath);        // TODO evaluate overwrite crash?
        if(scanf("%c", &choice) != 1){
            printf("Invalid choice input. Please try again.\n");
            return 1;
        }else{
            if(choice == 'y' || choice == 'Y'){
                printf("Overwriting output file: %s\n", outpath); // TODO delete files longer than the new output
            }else if(choice == 'n' || choice == 'N'){
                printf("Please input a new filepath for 'trace' command\n");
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

    // Set aquisiton values for a coarse run
    //TODO make sure that this doesnt crash the program somehow, when run back to back
    //set aquisition parameters
    int detChan = -1;
    double bias_scan_start_offset = -1000.0;
    double bias_scan_steps = 250.0;         
    double bias_scan_step_size = 8.000;     // very coarse
    double bias_scan_wait_time = 1.00;      // 1 ms is very fast
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_start_offset", &bias_scan_start_offset))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_steps", &bias_scan_steps))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_step_size", &bias_scan_step_size))==1){return 1;}
    if(CHECK_ERROR(xiaSetAcquisitionValues(detChan, "bias_scan_wait_time", &bias_scan_wait_time))==1){return 1;}

    // Loop over all channels and scan 

    char message[16] = "";

    for(detChan = 0; detChan < 32; detChan++){
        //start the run
        if(CHECK_ERROR(xiaDoSpecialRun(detChan, "begin_bias_scan", (void*)NULL)) == 1){return 1;}

        sprintf(message, "chan %d:  \t", detChan); // configure buffer bar message

        // do buffering bar
        int width = 40; 
        DWORD bufferTime = (DWORD)(bias_scan_steps * bias_scan_wait_time) / 100; //milliseconds // TODO set dynamically
        for(int percent = 0; percent <= 100; percent++){
            printBufferingBar(width, percent, message); // TODO this loop either runs too fast or too slow. 
            Sleep(bufferTime);  // Sleep 1% of the total time in ms
        }
        printf("\n"); 
        
        //TODO assess how to sync timing more effectively (EXTREMELY NECCESARY)
        if(CHECK_ERROR(xiaDoSpecialRun(detChan, "end_bias_scan", (void*)NULL)) == 1){return 1;}     
    }

    // Dynamically allocate space for traces (we only need one maybe)
    // and save traces to unscaled file

    //read output
    unsigned long biasLen = 0;
    if(CHECK_ERROR(xiaGetSpecialRunData(0, "bias_scan_trace_length", &biasLen)) == 1){return 1;} //get the bias scan length
    
    
    //TODO This is cringe way to do this -- REFACTOR!  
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

    // reset bias can aquisition values to defaults (maybe)

    return 0;
}


int validate_runstate(struct ProgramState* runState){

    // TODO fill this in the refactor on new branch

    return 0;
}