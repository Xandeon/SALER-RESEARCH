


#include <stdio.h>
#include <stdlib.h>

#include "handel.h"
#include "handel_errors.h"

#include "md_generic.h" //used for logging by XIA libraries


static void CHECK_ERROR(int status); // TODO need to create verbose error handler



int main(int argc, char *argv[]){

    int status;

    //read args and ini file
    char ini[256];
    
    if(argc < 2){
        printf("no .ini file provided\nUsage: .\\func_tests.exe [.ini]\n");
        exit(1);
    }

    sscanf(argv[1], "%s", ini);
    
    //set up logging, almost all functions write to a log so this is very important
    xiaSetLogLevel(MD_INFO);
    xiaSetLogOutput("func_tests.log");

    //load the .ini file 
    status = xiaInit(ini);
    CHECK_ERROR(status);

    return 0;
}

static void CHECK_ERROR(int status){
    //XIA_SUCCESS = 0 in handel_errors
    //if XIA_SUCCESS is 0 proceed in compilation
    if(status != XIA_SUCCESS){
        printf("Error Encountered: Status = %d\n", status);
        //add call to improved error decoder here
        exit(status);
    }

    //works for standalone files but need more robust error handling for application

}