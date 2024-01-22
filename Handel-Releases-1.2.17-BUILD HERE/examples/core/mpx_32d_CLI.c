
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Command Line Interface to build and test larger programs and functions more quickly
*/

// Standard C libraries
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// SALER Libraries
#include "error_messager.h" // Custom error message library
#include "color_console.h"  // Custom library for changing console output colors
#include "project_splash.h" // adds splash texts
#include "CLI_funcs.h"      // adds functions for MPX-32d that build on Handel Library

int main(){

    // Command Dictionary
    struct Command CommandDictionary[] = {
        {"help", "Shows List of all commands, 'help [command]' helps with a specific command", 
                 "'help' shows list of all commands or helps with a specific command\n\tUsage: help \n\tUsage: help [command]", 
                 doNothing, 0, NULL},
        {"exit", "Exits the program", 
                "'exit' exits the program\n\tUsage: exit", 
                doNothing, 0, NULL},
        {"test", "runs the CLI test command",
                "'test' runs the CLI test command\n\tUsage: test", 
                testComm, 0, NULL}
    };

    //loop vars 
    int numCommands = sizeof(CommandDictionary)/sizeof(CommandDictionary[0]);
    char input[CLI_MAX_INPUT_LENGTH];
    char** tokens = NULL;
    int runLoop = 1;
    int runStatus = 0;

    // display welcome text
    displaySplash(3);
    printf("Welcome to the BeEST & SALER Command Line Interface for the MPX-32d!\n");
    printf("Type \"help\" to get started\n");

    // main loop of program
    while(runLoop){
        printf(">");

         // get user input
        fgets(input, sizeof(input), stdin);

        printf("%s", input);

        if(strlen(input) == 1){ // fix to make sure program doesnt close when press enter with no command
            continue;
        }

        tokens = parse_input_string(input);

        //check for issue with input
        if(tokens == NULL){
            fprintf(stderr, "Issue parsing input or no input found\n");
            continue;
        }
        
        runStatus = findAndRunCommand(tokens, CommandDictionary, numCommands);

        if(runStatus == 2){
            break;
        }else if(runStatus == 1){
            continue;
        }

    }

    //replace with clean up function that takes pointer array to free all allocations
    printf("Cleaning up and Exiting.\n");
    free(tokens);
    return 0;
}








