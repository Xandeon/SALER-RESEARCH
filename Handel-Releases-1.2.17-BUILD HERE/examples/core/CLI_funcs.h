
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
//one instance of this main struct
 
struct ProgramState{
    int hardware_init;                       // 0 = not initialized, 1 = initialized
    int hardware_started;                    // 0 = not started, 1 = started
    char* ini_path;                          // path to configuration file
    int pulser_setting;                      // 0 = off, 1 = on
    int stj_relay_setting;                   // 0 = off, 1 = on
};

//structure to represent the result with value and type
//deprecated 
typedef struct ConvertedValue{
    int type;  // Type identifier (1 for int, 2 for float, etc.) 0 for invalid format
    union {
        int intValue;
        float floatValue;
        double doubleValue;
        char charValue;
        char* stringValue;
    } data;
} ConvertedValue;


// struct which helps identify and process commands
struct Command{
    const char* name;
    const char* description;
    const char* helpString;
    void (*function)();
    const int numVars;      // number of variables that function takes
    const char** format;    // format of variables that function takes i.e. %s, %d, %lf
                            /*
                            %c:                 Character
                            %d:                 Signed integer
                            %e or %E:           Scientific notation of floats (lowercase or uppercase)
                            %f:                 Float values
                            %g or %G:           Similar to %e or %E (lowercase or uppercase)
                            %hi:                Signed integer (short)
                            %hu:                Unsigned Integer (short)
                            %i:                 Signed integer
                            %l or %ld or %li:   Long
                            %lf:                Double
                            %Lf:                Long double
                            %lu:                Unsigned int or unsigned long
                            %lli or %lld:       Long long
                            %llu:               Unsigned long long
                            %o:                 Octal representation
                            %p:                 Pointer
                            %s:                 String
                            %u:                 Unsigned int
                            %x or %X:           Hexadecimal representation (lowercase or uppercase)
                            %n:                 Prints nothing (used for writing the number of characters printed so far)
                            %%:                 Prints the % character (escaping the % character)
                            
                            - :                 Minus (-) followed by any letter is a flag, shold be treated as char (%c)
                            */
                            // format is a point if %ptr
};


//command functions 

void testComm(void);
void testCommVars(char** inputs, struct ProgramState* runState); // format = {"%d", "%lu", "%s", "%lf"}, numVars = 4
void doNothing(void);
void helpBasic(const struct Command* comms, int numCommands);

// internal functions
void printProgramState(const struct ProgramState* runState);
char** parse_input_string(const char* input);
ConvertedValue convertValue(char* value, char* format);
int findAndRunCommand(const char** tokens, const struct Command* comms, int numCommands, struct ProgramState* runState);
char* loadIniFile(const char *filePath);
int writeADCToFile(const char *filename, const unsigned long *array, size_t length);
int CHECK_ERROR(int status);
int CHECK_ERROR_KILL(int status);
void printBufferingBar(int width, int percent, const char* message);
int validate_runstate(struct ProgramState* runState);

// Handel Accessing Functions
int initialize_system(const char* filepath, struct ProgramState* runState);
int start_hardware(struct ProgramState* runState);
int get_trace(char** tokens, struct ProgramState* runState);
int set_pulser(char** tokens, struct ProgramState* runState);
int set_relay(char** tokens, struct ProgramState* runState);
int get_bias_scan(char** tokens, struct ProgramState* runState);
int performance_scan(char** tokens, struct ProgramState* runState);

#endif // CLI_FUNCS_H



