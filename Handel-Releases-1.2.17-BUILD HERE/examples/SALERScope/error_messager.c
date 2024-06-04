
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
 This file contains functions to handle errors defined in handel_errors.h
 It creates an array of structs that contains more detailed error messages
 corresponding to the status error codes. 

 XIA logs are pretty descriptive about issues already, this will be useful
 in a user interface environment however
*/

/* Updates:
 ------------------------------- 11/27/2023 -------------------------------
 - file created
 - getErrorMessage() defined
 - struct array for handel_errors.h defined
 - main function for testing
*/

#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

#include "error_messager.h"
#include "color_console.h"
#include "timestamp_print.h"

// Define struct for error codes and string
struct HandelErrorCode{
    int statusCode;
    const char* message;
}; 


/*Basic Error Checking Function, DOES NOT STOP PROGRAM
    Checks status code and outputs error message
    status:     code returned by XIA functions. 0 = success
*/
int CHECK_ERROR(int status){
  
    const char* errorMessage;

    if(status != 0){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        timestamped_printf("Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
        return status;
    }

    return 0;

}

//Function for getting error messages from the status codes
const char* getErrorMessage(int errorCode){

    //Array of structs containing codes and messages
    static const struct HandelErrorCode errorCodesArray[] = {
        /* I/O level error codes 1-100 */
        {0, "The routine succeeded."},
        {1, "Failed to open file"},
        {2, "file Error, check log"},
        {3, "no section"},
        {4, "Format Error"},
        {5, "Attempted to configure options in an illegal order"},
        {6, "File random access unable to find name-value pair"},
        {7, "Error getting file position."},
        /* DSP/FIPPI level error codes 201-300  */
        {201, "The decimation read from the hardware does not match a known value"},
        {202, "Calculated SLOWLEN value is out-of-range"},
        {203, "Calculated SLOWGAP value is out-of-range"},
        {204, "Attempt to set the Peaking or Gap time s.t. P+G>31"},
        {205, "Calculated FASTLEN value is out-of-range"},
        {206, "Calculated FASTGAP value is out-of-range"},
        {207, "Attempt to set the Peaking or Gap time s.t. P+G>31"},
        {208, "Baseline filter length is out-of-range"},
        /* Configuration errors 301-400 */
        {301, "Initialization Error"},
        {302, "A module, detector, or firmware item with the given alias is not defined."},
        {303, "Alias Exists"},
        {304, "Bad value"},
        {305, "Infinite Loop"},
        {306, "Specified name is not valid"},
        {307, "Specified PTRR is not valid for this alias"},
        {308, "Alias name length exceeds #MAXALIAS_LEN"},
        {309, "Must at least one module before"},
        {310, "The specified interface does not exist"},
        {311, "An interface must defined before more information is specified"},
        {312, "Specified information doesn't apply to this interface"},
        {313, "Number of channels for this module is set to 0"},
        {314, "Specified channel index is invalid or out-of-range"},
        {315, "Specified name cannot be modified once set"},
        {316, "Specified detChan value is invalid"},
        {317, "The DetChanElement type specified is invalid"},
        {318, "This routine only operates on detChans that are sets"},
        {319, "Board type is unknown"},
        {320, "No detChans are currently defined"},
        {321, "Unable to locate the Acquisition value requested"},
        {322, "Pointer is out of synch when it should be valid"},
        {323, "FirmwareSet has a FDD file defined and this only works with PTRRs"},
        {324, "Requested filename information is set to NULL"},
        {325, "User specified an alias index that doesn't exist"},
        {326, "Null alias passed into function"},
        {327, "Null name passed into function"},
        {328, "Null value passed into function"},
        {329, "Module needs board_type"},
        {330, "Unknown item"},
        {331, "Module type can not be redefined once set"},
        {332, "No FDD temporary path defined for this firmware."},
        {333, "Specified path was NULL."},
        /* Starting at 350 are codes used to represent config errors found byxiaStartSystem().*/
        {350, "A FirmwareSet may not contain both an FDD and seperate Firmware definitions"},
        {351, "Peaking time ranges in the Firmware definitions may not overlap"},
        {352, "Either the FiPPI or DSP file is missing from a Firmware element"},
        {353, "A polarity value is missing from a Detector element"},
        {354, "A gain value is missing from a Detector element"},
        {355, "The interface this channel requires is missing"},
        {356, "The epp_address information is missing for this channel"},
        {357, "The wrong number of channels are assigned to this module"},
        {358, "Some of the required defaults are missing"},
        {359, "There are too many or too few bins for this module type"},
        {360, "The type for the current detector is not specified properly"},
        {361, "No MMU defined and/or required for this module"},
        {362, "No firmware set defined"},
        {363, "No FDD defined in the firmware set"},
        {364, "The detector type is wrong for the requested operation"},
        /* Host machine error codes 401-500 */
        {401, "Unable to allocate memory"},
        {402, "XerXes returned an error. Check log error output."},
        {403, "MD layer returned an error"},
        {404, "EOF encountered"},
        {405, "XerXes says a normal run is still active"},
        {406, "The hardware says a control run is still active"},
        /* Miscellaneous errors 501-600 */
        {501, "Unknown"},
        {507, "Improper file type specified"},
        {508, "There are no more instances of the name specified. Pos set to end"},
        {509, "Invalid string format"},
        {510, "The routine is unimplemented in this version"},
        {511, "A parameter mismatch was found with XIA_PARAM_DEBUG enabled."},
        /* PSL errors 601-700 */
        {601, "The specified firmware is not supported by this board type"},
        {602, "The specified firmware type is unknown"},
        {603, "The specified acquisition value is not supported"},
        {604, "The specified acquisition value is unknown"},
        {605, "The specified peaking time is out-of-range for this product"},
        {606, "The specified peaking time does not have a PTRR associated with it"},
        {607, "The specified treshold is out-of-range"},
        {608, "The data in the values cache is out-of-sync"},
        {609, "The specified gain is out-of-range for this produce"},
        {610, "Timeout waiting for BUSY"},
        {611, "The specified special run is not supported for this module"},
        {612, "The specified value of tracewait (in ns) is out-of-range"},
        {613, "The PSL layer encountered an error creating a Defaults element"},
        {614, "Error loading filter info from either a FDD file or the Firmware configuration"},
        {615, "Specified acquisition value is required for this product and can't be removed"},
        {616, "Handel was unable to converge on a stable gain value"},
        {617, "Handel does not recognize this run type"},
        {618, "Handel attempted to overrun an internal buffer boundry"},
        {619, "Handel attempted to overrun the event buffer boundry"},
        {620, "Handel was asked to set a Data length to zero for readout"},
        {621, "Handel was unable to perform a linear fit to some data"},
        {622, "Required PTRR is missing"},
        {623, "Error parsing DSP"},
        {624, "Error not definede by XIA"},
        {625, "Specified bin width is out-of-range"},
        {626, "An attempt was made to set the gaindac on a board that doesn't have a VGA"},
        {627, "Specified detector type value is out-of-range"},
        {628, "Specified low MCA limit is out-of-range"},
        {629, "bytes_per_bin is out-of-range"},
        {630, "Specified FiPPI is out-fo-range"},
        {631, "Unable to find DSP parameter in list"},
        {632, "Error opening a handle in the XW library"},
        {633, "Error adding to a handle in the XW library"},
        {634, "Error writing out a handle in the XW library"},
        {635, "Returned value inconsistent with sent value"},
        {636, "Specifed polarity is out-of-range"},
        {637, "Specified SCA number is out-of-range"},
        {638, "Specified SCA bin is either too high or too low"},
        {639, "MCA bin width is out-of-range"},
        {640, "Unknown PRESET run type specified"},
        {641, "Gain trim out-of-range"},
        {642, "Returned GENSET doesn't match the set GENSET"},
        {643, "The specified number of MCA bins is out of range"},
        {644, "The specified value for PEAKINT is out-of-range."},
        {645, "The specified value for PEAKSAM is out-of-range."},
        {646, "The specified value for MAXWIDTH is out-of-range."},
        {647, "A NULL file type was specified"},
        {648, "Gain scale factor is not valid"},
        {649, "The specified info array is NULL"},
        {650, "Unknown parameter data type"},
        {651, "The specified number of SCAs is more then the maximum allowed"},
        {652, "Requested buffer is unknown"},
        {653, "Mapping mode is currently not installed/enabled"},
        {654, "Time out waiting for buffer to clear"},
        {655, "Unknown mapping point control."},
        {656, "The hardware is reporting an invalid clock speed."},
        {657, "Passed in decimation is invalid."},
        {658, "Specified value for synchronous run is bad."},
        {659, "Requested preset value is out-of-range."},
        {660, "Memory length is invalid."},
        {661, "Preamp type is unknown."},
        {662, "The specified DAC target is out of range."},
        {663, "The specified DAC tolerance is out of range."},
        {664, "Specified trigger setting is invalid."},
        {665, "The specified event length is out of range."},
        {666, "The specified pre-buffer length is out of range."},
        {667, "The specified high voltage value is out of range."},
        {668, "The specified peak mode is out of range."},
        {669, "The specified preamp type is not supported by current firmware."},
        {670, "The calculated energy coefficient values are out of range."},
        {671, "The specified step value is too large for the Alpha pulser veto pulse."},
        {672, "The specified trigger signal output is out of range."},
        {673, "The specified livetime signal output is out of range."},
        {674, "Unknown mapping mode value specified."},
        {675, "Illegal list mode variant."},
        {676, "List mode upper length word is malformed."},
        {677, "Clear Buffer Size length is too large."},
        {678, "UltraLo electrode size is invalid."},
        {679, "Specified threshold is out-of-range."},
        {680, "Direct USB command failed due to busy USB."},
        {681, "UltraLo moisture meter response is malformed."},
        {682, "UltraLo moisture meter status is invalid."},
        {683, "UltraLo moisture meter value is invalid."},
        {684, "No events to retrieve from the event buffer."},
        {685, "The specified run data is not supported"},
        {686, "The parameter passed in is out of range."},
        {687, "UART passthrough command error"},
        /* XUP errors 701-800 */
        {701, "XUP version is not supported"},
        {702, "checksum mismatch in the XUP"},
        {703, "Requested BAK file cannot be opened"},
        {704, "Size read from file is incorrect"},
        {705, "Specified access file isn't valid"},
        {706, "The number of filter parameters in the FDD doesn't match the number requires for the hardware"},
        /* Unit Test Errors 801 - 900 */
        {801, "Unit Test Failed"}
    };

     // Calculate the size of the array
    size_t numErrorCodes = sizeof(errorCodesArray) / sizeof(errorCodesArray[0]);

    // Validate error code input (need to update if want to include xerxes error codes > 4000)
    if (errorCode < 0 || errorCode > errorCodesArray[numErrorCodes - 1].statusCode) {
        return "Invalid error status code";
    }

    // Search for the error code in the array
    for (size_t i = 0; i < numErrorCodes; ++i) {
        if (errorCodesArray[i].statusCode == errorCode) {
            return errorCodesArray[i].message;
        }
    }

    // Return a noErrorFound message if the error code is not found
    const char* noErrorCodeFound = "No corresponding error for the status code";
    return noErrorCodeFound;

};










