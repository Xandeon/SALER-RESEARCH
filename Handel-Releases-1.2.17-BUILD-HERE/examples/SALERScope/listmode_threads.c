
// Benjamin Waters | CSM SALER Research | 7/1/2024


#include "handel_api_queue.h"
#include "tasks.h"
#include "timestamp_print.h"
#include "color_console.h"
#include "listmode_threads.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>


// ------------------------------ Critical Sections and Other Management Variables ---------------







// -------------------------------------- List Mode Manager Thread -------------------------------


DWORD WINAPI ListmodeManagerThread(LPVOID lpParam){
    ListmodeManagerThreadParams* info = (ListmodeManagerThreadParams*) lpParam;
    



    timestamped_printf("[ListmodeManagerThread]: Exiting\n");
    return 0;
}

// -------------------------------------- Module Threads -----------------------------------------

DWORD WINAPI ListmodeModuleThread(LPVOID lpParam){
    ListmodeModuleThreadParams* info = (ListmodeModuleThreadParams*) lpParam;





    timestamped_printf("[ListmodeModuleThread_%d]: Exiting\n", info->id);
    return 0;
}


// -------------------------------- Module Thread Helper Functions -------------------------------




// -------------------------------------- File Writing Threads -----------------------------------

DWORD WINAPI ListmodeFileWriteThread(LPVOID lpParam){
    ListmodeFileWriteThreadParams* info = (ListmodeFileWriteThreadParams*) lpParam;



    timestamped_printf("[ListmodeFileWriteThread_%d]: Exiting\n", info->id);
    return 0;
}


// --------------------------------- File Writing Helper Functions -------------------------------