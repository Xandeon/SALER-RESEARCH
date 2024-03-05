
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
    char* format_init[1] = {"%f"};
    char* format_gettrace[5] = {"%d", "%s", "%lf", "%lf", "%s"};
    char* format_setpulser[1] = {"%s"};
    char* format_relay[1] = {"%s"};
    char* format_biasscan[2] = {"%d", "%s"};
    char* format_perfscan[1] = {"%s"};
    char* format_traceall[8] = {"%s", "%lf", "%lf", "%lf", "%lf", "%lf", "%lf", "%lf"};
    char* format_tracecont[5] = {"%s", "%s", "%lf", "%lf", "%d"};
    char* format_newtrace[7] = {"%d", "%s", "%lf","%lf","%lf","%lf","%lf"};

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
        {"init", "attempts to initializes the software for MPX-32D hardware with a specified configuration file",
                "'init' launches the Handel API and attempts to detect hardware.\n\tUsage: init [path_to_ini.ini]\n",
                initialize_system, 1, format_init},
        {"start", "attempts to start the MPX-32D Hardware",
                "'start' tries to turn on the MPX-32D hardware\n\tUsage: start",
                start_hardware, 0, NULL},
        {"trace", "attempts a special aquistion task on a specifed channel. do 'help gettrace' for more info.",
                "'trace' will take a trace of a specified type and save the output to a specified destination.\n"
                "\tUsage: trace [channel#] [trace_type] [save_file_path.txt]\n"
                "\tparams:\n"
                "\t\t-[channel#] : -1 for all channels, 0-31 for a specific channel\n"
                "\t\t-[trace_type]:\n"
                "\t\t - adc_trace\n"
                "\t\t - adc_average\n"
                "\t\t - fast_filter\n"
                "\t\t - baseline_samples\n"
                "\t\t - baseline_average\n"
                "\t\t - subtracted_baseline_samples\n"
                "\t\t - scaled_baseline_samples\n"
                "\t\t - variance\n"
                "\t\t - raw_energy\n"
                "\t\t - subtracted_raw_energy\n"
                "\t\t - scaled_energy\n"
                "\t\t-[?] - literally no idea what this is so set it to zero (no documentation)\n"
                "\t\t-[tracewait] - nanoseconds, not sure where this applies yet.\n"
                "\t\t-[save_file_path.txt] : WILL OVERWRITE EXISTING FILE, or create new file\n",
                get_trace, 5, format_gettrace},
        {"traceall", "runs a simultaneous trace on all channels",
                "'traceall' will run a trace on all channels and save to a user specified filepath\n"
                "\tUSAGE: traceall [save_file_path] [sampling_interval] [trace_trigger_enable] [trace_trigger_position]...\n"
                "\t       ...[trigger_gap_time] [trigger_peaking_time] [trigger_threshold] [energy_threshold]\n"
                "\tUSER Inputs:\n"
                "\t\t- [save_file_path] : WILL OVERWRITE EXISTING FILE, or create new file\n"            
                "\t\t  For the following inputs use '-1' to use default for each value:\n" 
                "\t\t- [sampling_interval]           sampling interval in nanoseconds: Default: 500 ns\n" 
                "\t\t- [trace_trigger_enable]        0 or 1                            Default: 1        (RECOMMENDED)\n"    
                "\t\t- [trace_trigger_position]      0-255 ADC units.                  Default: 50\n" 
                "\t\t- [trigger_gap_time]            microseconds                      Default: 0.0      (RECOMMENDED)\n" 
                "\t\t- [trigger_peaking_time]        microseconds                      Default: 0.100 us (RECOMMENDED)\n" 
                "\t\t- [trigger_threshold]           eV's, 0 disables filter           Default: 0.0      (RECOMMENDED)\n" 
                "\t\t- [energy_threshold]            eV's                              Default: 100      (RECOMMENDED)\n", 
                trace_all, 8, format_traceall},
        {"tracecont", "continuously runs a trace on all channels",
                "'tracecont' will run all 32 channels simultaneously for a specified number of trace captures\n"
                "\tUSAGE: tracecont [conf_file_path.txt] [bin_file_path.bin] [sampling_interval] [trace_trigger_position] [num_traces]\n"
                "\tUSER Inputs:\n"
                "\t\t- [conf_file_path.txt]    output path for configuration/scaling information\n"
                "\t\t- [bin_file_path.bin]    output path for continuous trace output stream\n"
                "\t\tFor the following use -1 to default.\n"
                "\t\t- [sampling_interval]           sampling interval in nanoseconds    Default: 500 ns\n"
                "\t\t- [trace_trigger_position]      0-255 ADC units.                    Default: 50\n"
                "\t\t- [num_traces]                  Number of traces to stop after      Default: 1\n",
                continuous_trace_all, 5, format_tracecont},
        {"pulser", "enables or disables the pulser",
                "'pulser' will enable or disable the pulser output. This is used for testing without STJ's\n"
                "\tUsage: pulser [on/off]\n",
                set_pulser, 1, format_setpulser},
        {"relay", "enables or disables the STJ relay",
                "'relay' will enable or disable the STJ relay. Turn this on to bias scan STJ's, off to bias scan a resistor\n"
                "\tUsage: relay [on/off]\n",
                set_relay, 1, format_relay},
        {"biasscan", "performs a bias scan on a specified channel using default parameters",
                "'biasscan' will preform a bias scan on a specified channel and save the output to a specified location\n"
                "\tUsage: biasscan [channel] [save_file_path.txt]\n"
                "\t\t-[channel#] : 0 to 31 to specify channel to scan\n"
                "\t\t-[save_file_path.txt] : WILL OVERWRITE EXISTING FILE, or create new file\n",
                get_bias_scan, 2, format_biasscan},
        {"perfscan", "performs a coarse bias scan on all channels to assess individual channel fidelty quickly",
                "'perfscan' performs a coarse bias scan on all channels to assess individual channel health quickly\n"
                "\tUsage: perfscan [save_file_path.txt]\n"
                "\t\t-[save_file_path.txt] : WILL OVERWRITE EXISTING FILE, or create new file\n",
                performance_scan, 1, format_perfscan},
        {"dspdump", "Dumps the DSP parameters in an unorganized table",
                "'dspdump' will print out the DSP parameters in an unorganized table\n",
                CLI_dsp_dump, 0, NULL},
        {"newtrace", "performs a trace capture task based on user input",
                "'newtrace' performs a variety of trace capture task based on user input\n"
                "\t- [num_traces] : the number of traces to capture\n"
                "\t\t- num_traces = 1, Will write a human readable csv and binary file\n"
                "\t\t- num_traces > 1, Will write a human readable csv for configuration info and timestamps and binary file of traces\n"
                "\t- [filepath] : the output path for both files. Do not include file extension\n"
                "\tFor the following, use -1 to use the default value.\n"
                "\t- [sampling_interval] : sampling interval in nanoseconds                Default: 20\n"
                "\t- [samples] : # of samples, also known as TRACELEN                      Default: 8192\n"
                "\t- [trace_trigger_position] : 0-255 ADC units, Recommended: 30 to 50     Default: 50\n"
                "\t- [trigger_threshold] : Not well understood,  Recommended: default      Default: 0\n"
                "\t- [energy_threshold] : Energy threshold (eV) for Triggering             Default: ~100\n",
                CLI_trace, 7, format_newtrace}
    };


    //Program state struct
    struct ProgramState runState = {
        0,      // software initialized | 0 = not initialized, 1 = initialized
        0,      // hardware initialized | 0 = not started, 1 = started
        NULL,      // configuration.ini filepath
        0,      // Pulser disabled by default
        0       // STJ relay disabled by default
    };

    //loop vars 
    int numCommands = sizeof(CommandDictionary)/sizeof(CommandDictionary[0]);
    char input[CLI_MAX_INPUT_LENGTH];
    char** tokens = NULL;
    int runLoop = 1;
    int runStatus = 0;

    // display welcome text
    displaySplash(PROJECT_BEEST);
    printf("Welcome to the BeEST & SALER Command Line Interface for the MPX-32d!\n");
    printf("Type \"help\" to get started\n");

    // main loop of program
    while(runLoop){
        setConsoleColor(CMD_COLOR_RED);
        printf(">");
        setConsoleColor(CMD_COLOR_RESET);

         // get user input
        fgets(input, sizeof(input), stdin);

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
        runStatus = findAndRunCommand(tokens, CommandDictionary, numCommands, &runState);

        if(runStatus == 2){
            break;
        }else if(runStatus == 1){
            continue;
        }

    }
 
    //replace with clean up function that takes pointer array to free all allocations
    printf("Cleaning up and Exiting.\n");
    free(runState.ini_path);
    free(tokens);
    return 0;
}








