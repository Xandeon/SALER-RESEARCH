
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Functions for Command Line Interface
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
    setConsoleColor(CMD_COLOR_RESET);

    printf("\n---------------------------------------------------------------------------------c---------- \n");
    return;
}

/* Finds and runs the users command if it exists. 
*/
int findAndRunCommand(const char** tokens,const struct Command* comms, int numCommands){

    int foundCommand = 0;
    int count = 0;

    //  'help' and 'exit' are special commands
    if(strcmp(tokens[0], "exit") == 0){
        return 2;   //return 2 to exit the program
    } 
    if(strcmp(tokens[0], "help") == 0){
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

    //look for non-special command
    foundCommand = 0;

    for(int i = 0; i < numCommands; i++){
        if(strcmp(tokens[0], comms[i].name) == 0 && !foundCommand){

            foundCommand = 1;
            if (comms[i].format == NULL){
                comms[i].function();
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
                

                // step two: validate each token against its corresponding format specifier
                    //if  validation fails notify the user

                // step three: if all validation passes, pass tokens to the function. the function does the cast itstlef    

                comms[i].function(tokens);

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

/* Test command That takes variables from spaghetti code variable passing infrastructure
*/
void testCommVars(char** inputs){   // format = {"%d", "%lu", "%s", "%lf"}, numVars = 4
    // CLI Vars
    char* format[4] = {"%d", "%lu", "%s", "%lf"};
    int numVars = 4;

    // Function -----------------------

    //TODO CAST strings to vars

    printf("Test Command for dynamic variable to functions\n");
    for(int i = 0; i < numVars; i++){
        printf(format[i], inputs[i+1]);
        printf("\n");
    }
    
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

int initialize_system(const char* filepath, struct ProgramState runState){
    
    //initialize the XIA system
    
    return 0;
}