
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

    //Formats
    char* format_testCommVars[4] = {"%d", "%lu", "%s", "%lf"};

    // Command Dictionary
    struct Command CommandDictionary[] = {
        {"help", "Shows List of all commands, 'help [command]' helps with a specific command", 
                 "'help' shows list of all commands or helps with a specific command\n\tUsage: help \n\tUsage: help [command]\n", 
                 doNothing, 0, NULL},
        {"exit", "Exits the program", 
                "'exit' exits the program\n\tUsage: exit\n", 
                doNothing, 0, NULL},
        {"test", "runs the CLI test command",
                "'test' runs the CLI test command\n\tUsage: test\n", 
                testComm, 0, NULL},
        {"testvars", "runs CLI variable passing test command",
                "'testvars' runs the CLI variable passing test command\n\tUsage: testvars [int] [unsigned long] [string] [double]\n",
                testCommVars, 4, format_testCommVars}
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
        setConsoleColor(CMD_COLOR_RED);
        printf(">");
        setConsoleColor(CMD_COLOR_RESET);

         // get user input
        fgets(input, sizeof(input), stdin);

        //TODO make so doesnt crash if string of delimiters
        if(strlen(input) == 1){ // makes sure program doesnt close when press enter with no command
            continue;
        }

        tokens = parse_input_string(input); //parse command into tokens

        //check for issue with input not filling
        if(tokens == NULL){
            fprintf(stderr, "Issue parsing input or no input found\n");
            continue;
        }
        
        //run the command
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








