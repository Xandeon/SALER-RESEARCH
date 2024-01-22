
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Library for Command Line Interface
*/

#ifndef CLI_FUNCS_H
#define CLI_FUNCS_H

#define CLI_MAX_INPUT_LENGTH 1024
#define CLI_MAX_INPUT_TOKENS 32


struct Command {
    const char* name;
    const char* description;
    const char* helpString;
    void (*function)();
    const int numVars;      // number of variables that function takes
    const char** format;    // format of variables that function takes i.e. %s, %d, %lf
};


//command functions 

void testComm(void);
void doNothing(void);
void helpBasic(const struct Command* comms, int numCommands);

// internal functions

char** parse_input_string(const char* input);
int findAndRunCommand(const char** tokens, const struct Command* comms, int numCommands);
char* loadIniFile(const char *filePath);
int CHECK_ERROR(int status);
int CHECK_ERROR_KILL(int status);

#endif // CLI_FUNCS_H






