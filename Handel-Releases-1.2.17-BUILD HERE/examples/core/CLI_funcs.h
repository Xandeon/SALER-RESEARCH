
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Library for Command Line Interface
*/

#ifndef CLI_FUNCS_H
#define CLI_FUNCS_H

#define CLI_MAX_INPUT_LENGTH 1024
#define CLI_MAX_INPUT_TOKENS 32
#define CLI_MAX_STRING_LENGTH 256
#define CLI_MAX_INI_PATH 256
#define CLI_MAX_FILEPATH_LENGTH 256
#define CLI_NUM_CHANNELS 32             // make this dynamic


//struct which holds run time information. Basically a class, but there should only be
//one instance of this main struct. It is intrinsically coupled to the Interface with Handel
 
struct ProgramState{
    int hardware_init;                       // 0 = not initialized, 1 = initialized
    int hardware_started;                    // 0 = not started, 1 = started
    char* ini_path;                          // path to configuration file
    int pulser_setting;                      // 0 = off, 1 = on
    int stj_relay_setting;                   // 0 = off, 1 = on
};


// struct which helps identify and process commands
struct Command{
    const char* name;
    const char* description;
    const char* helpString;
    void (*function)();
    const int numVars;      // number of variables that function takes
    const char** format;    // format of variables that function takes i.e. %s, %d, %lf
};



//CLI Managing Functions
//command functions 
void testComm(void);
void doNothing(void);
void helpBasic(const struct Command* comms, int numCommands);
void printProgramState(const struct ProgramState* runState);
char** parse_input_string(const char* input);
int findAndRunCommand(const char** tokens, const struct Command* comms, int numCommands, struct ProgramState* runState);
char* loadIniFile(const char *filePath); // TODO could be renamed
int validate_runstate(struct ProgramState* runState);

// Handel Accessing Functions, for CLI
int initialize_system(const char* filepath, struct ProgramState* runState);
int start_hardware(struct ProgramState* runState);
int set_pulser(char** tokens, struct ProgramState* runState);
int set_relay(char** tokens, struct ProgramState* runState);
int get_bias_scan(char** tokens, struct ProgramState* runState);
int performance_scan(char** tokens, struct ProgramState* runState);


//utilities
int set_trigger_defaults(void);


//REFACTOR ABOVE INTO THESE SECTIONS: ----------------------------------------------------------------------------------- REFACTOR DOWN


//CLI wrapper functions for Handel Accessing Functions

int CLI_dsp_dump(struct ProgramState* runState);
int CLI_channel_parameter_dump(char** tokens, struct ProgramState* runState);
int CLI_trace(char** tokens, struct ProgramState* runState);

//Handle accessing and Internal Functions + utils

int dsp_dump(void);
int channel_parameter_dump(int detChan, int numChannels);

//traces

int set_trace_aquisition_values(double TRACELEN, double trace_trigger_position, double trigger_threshold, double energy_threshold);
int trace(const double* info);

int append_trace_block_to_CSV(FILE* file, unsigned long** traces, int TRACELEN, int numChannels);
int append_trace_block_to_binary(FILE* file, unsigned long** traces, int TRACELEN, int numChannels);
int append_time_stamp_to_CSV(FILE* file, char* timestamp);

//bias scans 

int run_bias_scan(const int detChan, const double bias_scan_start_offset, const double bias_scan_steps, 
                                const double bias_scan_step_size, const double bias_scan_wait_time, const int verbose);


//utilities

int writeADCToFile(const char *filename, const unsigned long *array, size_t length); // Deprecate
void write_trace_to_binary(unsigned long** traces, int numChannels, FILE* file);
void get_UTC_time_stamp(char* timestring);
int CHECK_ERROR(int status);
int CHECK_ERROR_KILL(int status);
void printBufferingBar(int width, int percent, const char* message);
void setCursorVisibility(int isVisible);
int validate_outpath(const char* outpath);
int ValidateUserInput(const char* input, char* name, double* output, double default_value, double min, double max);



// PROTOTPYING AREA (TO BE SORTED)

void gotoXY(int x, int y);

// Channel toggling
int CLI_display_channel_enable_settings(struct ProgramState* runState);
int display_channel_enable_settings();

void printBinary(unsigned long num);

int CLI_toggle_channel(char** tokens, struct ProgramState* runState);
int toggle_channel(int detChan);

// Listmode prototype

int CLI_listmode(char** tokens, struct ProgramState* runState);
int listmode(int numBuffers, char* outfile_name);
int processBuffer(char buf, FILE* outpath);
int waitForBuffer(char buf);
unsigned long* readBuffer(char buf, unsigned long* bufLen);
static int WriteBuffer(unsigned long *buffer, unsigned long buffer_len, FILE *f);
static int ConvertBuffer(unsigned long n_bytes, unsigned long *data, unsigned short *parsed);


// Parameter Changing prototype

int CLI_set_adc_gain(char** tokens, struct ProgramState* runState);
int set_adc_gain(int detChan, int bank, double new_gain); // TODO add multiple detector support/ might be done with detchan


int adjust_offset(double offset);


#endif // CLI_FUNCS_H


