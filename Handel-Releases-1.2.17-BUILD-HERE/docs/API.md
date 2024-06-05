# Handel API

1. **`xiaGetModules` Function:**
   - Purpose: Retrieves a list of module aliases connected to the system.
   - Parameters:
     - `modules`: A string array representing module aliases.
   - Usage: Obtains the number of modules in the system, allocates memory for module aliases, retrieves the module list, and prints the aliases.

2. **`xiaGetModules_VB` Function:**
   - Purpose: Gets a module alias by index, serving as a replacement for `xiaGetModules` in scenarios where an array of strings cannot be passed.
   - Parameters:
     - `index`: Position of the module alias in the system.
     - `alias`: Alias of the module located at the specified index.
   - Usage: Allocates memory for aliases, retrieves module aliases by index, and prints the aliases.

3. **`xiaGetModuleItem` Function:**
   - Purpose: Retrieves information from a module's configuration, such as module type, interface, number of channels, channel aliases, etc.
   - Parameters:
     - `alias`: A valid module alias.
     - `name`: Name of the value to retrieve.
     - `value`: Void pointer to a variable where the returned data will be stored.
   - Usage: Retrieves specific information about a module's configuration and prints the result.

4. **Enumerating Modules and Channels:**
   - Provides examples of how to loop through all modules and channels, performing actions on each detChan.
   - Demonstrates how to use `xiaGetModules_VB` and `xiaGetModuleItem` to retrieve information about modules and channels in the system.


The provided documentation describes three important routines for starting the system and managing firmware in the context of XIA spectroscopy hardware and the Handel API. Here's a breakdown of each routine:

1. **`xiaStartSystem` Function:**
   - **Purpose:** Initiates the system defined via an .ini file. It connects to the hardware, downloads firmware, and sets up the system for data acquisition.
   - **Return Codes:** Various return codes indicating potential issues or errors during system startup.
   - **Usage:** 
     ```c
     int status;
     /* Assume a system has been created dynamically or loaded from an .ini file. */
     status = xiaStartSystem();
     if (status != XIA_SUCCESS) {
         /* ERROR Starting system */
     }
     ```

2. **`xiaDownloadFirmware` Function:**
   - **Purpose:** Downloads specified firmware type to a given detChan. Recognized firmware types include "dsp," "fippi," "user_dsp," "user_fippi," and "system_fpga."
   - **Parameters:**
     - `detChan`: The detChan to download firmware to.
     - `type`: The type of firmware to download.
   - **Return Codes:** Various return codes indicating potential issues or errors during firmware download.
   - **Usage:**
     ```c
     int status;
     /* Set up a valid system here */
     status = xiaStartSystem();
     if (status != XIA_SUCCESS) {
         /* ERROR starting system */
     }
     /* Want to start DSP code again */
     status = xiaDownloadFirmware(0, "dsp");
     if (status != XIA_SUCCESS) {
         /* ERROR downloading DSP to detChan 0 */
     }
     ```

3. **`xiaBoardOperation` Function:**
   - **Purpose:** Performs product-specific queries and operations on a given detChan.
   - **Parameters:**
     - `detChan`: The detChan to apply the acquisition value to.
     - `name`: Type of data to pass or return.
     - `value`: Variable to return the data in.
   - **Return Codes:** Various return codes indicating potential issues or errors during board operations.
   - **Usage:**
     ```c
     int status;
     double new_threshold = 1000.0;
     /* Set up a valid system here */
     status = xiaStartSystem();
     if (status != XIA_SUCCESS) {
         /* ERROR starting system */
     }
     /* Change trigger threshold to 1000 eV */
     status = xiaSetAcquisitionValue(0, "trigger_threshold", (void *)&new_threshold);
     if (status != XIA_SUCCESS) {
         /* ERROR setting trigger threshold */
     }
     printf("Trigger threshold now set to: %lf\n", new_threshold);
     ```

These routines provide essential functionality for initializing and configuring the XIA spectroscopy hardware system, downloading firmware, and performing board-specific operations. If you have any specific questions or if there's anything you'd like more clarification on, feel free to ask!

The provided code snippets document additional functions related to DSP parameter manipulation, particularly focusing on gaining information about DSP parameters. Let's review each function:

1. **`xiaGainOperation` Function:**
   - **Purpose:** Adjusts the specified channel’s settings to scale the energy value by the specified amount. It is typically used to adjust the preamplifier gain by the inverse of the delta.
   - **Parameters:**
     - `detChan`: The detChan or detChan set to apply the calibration to.
     - `name`: The type of gain operation, in this case, "calibrate_gain_trim."
     - `value`: The pointer to the gain delta value.
   - **Return Codes:** Various return codes indicating potential issues or errors during gain operation.
   - **Usage:**
     ```c
     double gainDelta = 2.0;
     status = xiaGainOperation(0, "calibrate_gain_trim", &gainDelta);
     if (status != XIA_SUCCESS) {
         /* ERROR Changing gain */
     }
     ```

2. **`xiaGainCalibrate` Function:**
   - **Purpose:** Deprecated. The functionality is now handled by `xiaGainOperation`.
   - **Parameters:**
     - `detChan`: The detChan or detChan set to apply the calibration to.
     - `deltaGain`: The factor by which to scale the gain.
   - **Return Codes:** Various return codes indicating potential issues or errors during gain calibration.
   - **Usage:**
     ```c
     int status;
     double calibEV = 5900.0;
     double peakEV = 0.0;
     double scaleFactor = calibEV / peakEV;
     status = xiaGainCalibrate(0, scaleFactor);
     if (status != XIA_SUCCESS) {
         /* ERROR calibrating gain */
     }
     ```

3. **`xiaGetParameter` Function:**
   - **Purpose:** Gets the current value of a DSP parameter for the specified channel.
   - **Parameters:**
     - `detChan`: The detChan to get the value from.
     - `name`: The name of the DSP parameter to retrieve.
     - `value`: The pointer to an unsigned short variable to return the value.
   - **Return Codes:** Various return codes indicating potential issues or errors during parameter retrieval.
   - **Usage:**
     ```c
     int status;
     unsigned short value;
     status = xiaGetParameter(0, "DECIMATION", &value);
     if (status != XIA_SUCCESS) {
         /* ERROR getting DECIMATION */
     }
     printf("Decimation = %u\n", value);
     ```

4. **`xiaSetParameter` Function:**
   - **Purpose:** Sets a DSP parameter for the specified channel.
   - **Parameters:**
     - `detChan`: The detChan or detChan set to set the DSP parameter on.
     - `name`: The name of the DSP parameter to set.
     - `value`: The value to set the DSP parameter to.
   - **Return Codes:** Various return codes indicating potential issues or errors during parameter setting.
   - **Usage:**
     ```c
     int status;
     unsigned short newThresh = 0x1000;
     status = xiaSetParameter(0, "THRESHOLD", newThresh);
     if (status != XIA_SUCCESS) {
         /* ERROR setting THRESHOLD */
     }
     ```

5. **`xiaGetNumParams` Function:**
   - **Purpose:** Returns the number of DSP parameters in the DSP code currently loaded on the specified detChan.
   - **Parameters:**
     - `detChan`: The detChan to get the number of parameters from.
     - `numParams`: The pointer to return the number of parameters.
   - **Return Codes:** Various return codes indicating potential issues or errors during the operation.
   - **Usage:**
     ```c
     int status;
     unsigned short numParams = 0;
     status = xiaGetNumParams(0, &numParams);
     if (status != XIA_SUCCESS) {
         /* ERROR getting number of DSP parameters */
     }
     printf("detChan 0 has %u DSP parameters.\n", numParams);
     ```

6. **`xiaGetParamData` Function:**
   - **Purpose:** Gets the parameter information specified by the name-value pair. This function is used to retrieve various information such as parameter names, values, access, lower bounds, and upper bounds.
   - **Parameters:**
     - `detChan`: The detChan to get the DSP parameter names and values from.
     - `name`: The name from the table corresponding to the desired type of DSP parameter information.
     - `value`: The value to set the DSP parameter information to, cast to void *.
   - **Return Codes:** Various return codes indicating potential issues or errors during parameter data retrieval.
   - **Usage:**
     ```c
     int status;
     unsigned short numParams = 0;
     unsigned short i;
     char **names = NULL;
     unsigned short *values = NULL;
     unsigned short *access = NULL;
     unsigned short *lowBounds = NULL;
     unsigned short *highBounds = NULL;
     /* Assume that a system has been loaded and that xiaStartSystem() has been called. */
     status = xiaGetNumParams(0, &numParams);
     if (status != XIA_SUCCESS) {
         /* ERROR getting number of DSP parameters */
     }
     names = (char **)malloc(numParams * sizeof(char *));
     /* Memory allocation checks... */
     for (i = 0; i < numParams; i++) {
         names[i] = (char *)malloc(MAXSYMBOL_LEN * sizeof(char));
         /* Memory allocation checks... */
     }
     values = (unsigned short *)malloc(numParams * sizeof(unsigned short));
     /* Memory allocation checks... */
     access = (unsigned short *)malloc(numParams * sizeof(unsigned short));
     /* Memory allocation checks... */
     lowBounds = (unsigned short *)malloc(numParams * sizeof(unsigned short));
     /* Memory allocation checks... */
     highBounds = (unsigned short *)malloc(numParams * sizeof(unsigned short));
     /* Memory allocation checks... */
     status = xiaGetParamData(0, "names", (void *)names);
     if (status != XIA_SUCCESS) {
         /* ERROR getting DSP parameter names */
     }
     status = xiaGetParamData(0, "values", (void *)values);
     if (status != XIA_SUCCESS) {
         /* ERROR getting DSP parameter values */
     }
     status = xiaGetParamData(0, "access", (void *)access);
     if (status != XIA_SUCCESS) {
         /* ERROR getting DSP parameter access information */
     }
     status = xiaGetParamData(0, "lower_bounds", (void *)lowBounds);
     if (status != XIA_SUCCESS) {
         /* ERROR getting DSP parameter lower bounds information */
     }
     status = xiaGetParamData(0, "upper_bounds", (void *)highBounds);
     if (status != XIA_SUCCESS) {
         /* ERROR getting DSP parameter upper bounds information */
     }
     for (i = 0; i < numParams; i++) {
         printf("%s = %

u: %u %u %u\n", names[i], values[i], access[i], lowBounds[i], highBounds[i]);
     }
     for (i = 0; i < numParams; i++) {
         free((void *)names[i]);
     }
     free((void *)names);
     names = NULL;
     free((void *)values);
     values = NULL;
     free((void *)access);
     access = NULL;
     free((void *)lowBounds);
     lowBounds = NULL;
     free((void *)highBounds);
     highBounds = NULL;
     ```

7. **`xiaGetParamName` Function:**
   - **Purpose:** Returns the DSP parameter name located at the specified index. This routine should be used when interfacing with a language that doesn’t support passing string arrays to DLLs, like Visual Basic.
   - **Parameters:**
     - `detChan`: The detChan to get the DSP parameter name from.
     - `index`: The index of the desired DSP parameter name in the complete DSP parameter name list.
     - `name`: A string of the proper length (MAXSYMBOL_LEN).
   - **Return Codes:** Various return codes indicating potential issues or errors during parameter name retrieval.
   - **Usage:**
     ```c
     int status;
     unsigned short numParams = 0;
     unsigned short i;
     char name[MAXSYMBOL_LEN];
     /* Assume that a valid system has been set up here */
     status = xiaGetNumParams(0, &numParams);
     if (status != XIA_SUCCESS) {
         /* ERROR getting number of DSP params */
     }
     for (i = 0; i < numParams; i++) {
         status = xiaGetParamName(0, i, name);
         if (status != XIA_SUCCESS) {
             /* ERROR getting DSP parameter name at index i */
         }
         printf("DSP Parameter Name at index = %u: %s\n", i, name);
     }
     ```

These functions provide various capabilities to interact with and retrieve information about DSP parameters, such as gaining, setting, getting, and accessing parameters, as well as obtaining parameter names and their associated information. The usage examples provided illustrate how these functions can be integrated into a larger system setup and control code.


The provided code snippets document routines related to run control and system configuration in a DSP system. Let's review each function:

1. **`xiaStartRun` Function:**
   - **Purpose:** Starts a run on the specified detChan or detChan set.
   - **Parameters:**
     - `detChan`: The detChan or detChan set on which to start a run.
     - `resume`: 0 to clear the MCA, 1 to resume without clearing the MCA.
   - **Return Codes:**
     - Various codes indicating potential issues or errors during run start.
   - **Usage:**
     ```c
     int status;
     status = xiaStartRun(0, 0);
     if (status != XIA_SUCCESS) {
         /* ERROR starting run */
     }
     ```

2. **`xiaStopRun` Function:**
   - **Purpose:** Stops a run on the specified channel(s).
   - **Parameters:**
     - `detChan`: The detChan or detChan set on which to stop the run.
   - **Return Codes:**
     - Various codes indicating potential issues or errors during run stop.
   - **Usage:**
     ```c
     int status;
     /* Start a run */
     status = xiaStartRun(0, 0);
     if (status != XIA_SUCCESS) {
         /* ERROR starting run */
     }
     /* Wait for data to be collected */
     status = xiaStopRun(0);
     if (status != XIA_SUCCESS) {
         /* ERROR stopping run */
     }
     ```

3. **`xiaGetRunData` Function:**
   - **Purpose:** Returns run data for the specified channel.
   - **Parameters:**
     - `detChan`: The detChan to get data from (must be a single detChan).
     - `name`: Type of data to get.
     - `value`: Variable to return the data in, cast into a void *.
   - **Return Codes:**
     - Various codes indicating potential issues or errors during data retrieval.
   - **Usage:**
     ```c
     int status;
     unsigned long mcaSize = 0;
     unsigned long *mca = NULL;
     /* Start a run and wait for data to collect */
     status = xiaGetRunData(0, "mca_length", (void *)&mcaSize);
     if (status != XIA_SUCCESS) {
         /* ERROR reading out mca_length */
     }
     mca = (unsigned long *)malloc(mcaSize * sizeof(unsigned long));
     if (mca == NULL) {
         /* Ran out of memory */
     }
     status = xiaGetRunData(0, "mca", (void *)mca);
     if (status != XIA_SUCCESS) {
         /* ERROR reading out mca data */
     }
     /* Process spectrum data here */
     ```

4. **`xiaDoSpecialRun` Function:**
   - **Purpose:** Starts and stops a special run on the specified channel.
   - **Parameters:**
     - `detChan`: The detChan or detChan set to start the special run on.
     - `name`: Type of special run to perform.
     - `info`: Additional information (if required) for the special run cast to void *.
   - **Return Codes:**
     - Various codes indicating potential issues or errors during special run execution.
   - **Usage:**
     ```c
     int status;
     double info[2] = { 0.0, 5000.0 };  /* tracewait of 5 microseconds (in nanoseconds) */
     /* Set up a valid system */
     status = xiaDoSpecialRun(0, "adc_trace", (void *)info);
     if (status != XIA_SUCCESS) {
         /* ERROR doing ADC trace run */
     }
     ```

5. **`xiaGetSpecialRunData` Function:**
   - **Purpose:** Returns data associated with a special run. For most special runs, this also stops the special run.
   - **Parameters:**
     - `detChan`: The detChan to get data from (must be a single detChan).
     - `name`: Type of data to get.
     - `value`: Variable to return the data in, cast into a void *.
   - **Return Codes:**
     - Various codes indicating potential issues or errors during data retrieval.
   - **Usage:**
     ```c
     int status;
     unsigned long adcLen = 0;
     unsigned long *adc = NULL;
     double info[2] = { 0.0, 5000.0 };  /* tracewait of 5 microseconds (in nanoseconds) */
     /* Set up a valid system */
     /* Start a special run (e.g., ADC trace) */
     status = xiaDoSpecialRun(0, "adc_trace", (void *)info);
     if (status != XIA_SUCCESS) {
         /* ERROR doing ADC trace run */
     }
     /* Get data associated with the special run */
     status = xiaGetSpecialRunData(0, "adc_trace_length", (void *)&adcLen);
     if (status != XIA_SUCCESS) {
         /* ERROR getting length of ADC trace */
     }
     adc = (unsigned long *)malloc(adcLen * sizeof(unsigned long));
     if (adc == NULL) {
         /* ERROR allocating memory for adc trace */
     }
     /* Stops the run and gets data */
     status = xiaGetSpecialRunData(0, "adc_trace", (void *)adc);
     if (status != XIA_SUCCESS) {
         /* ERROR getting ADC trace */
     }
     /* Post-process ADC trace data */
     ```

6. **`xiaLoadSystem` Function:**
   - **Purpose:** Loads a configuration file of the specified type and name.
   - **Parameters:**
     - `type`: Configuration file type to load (currently only supports "handel_ini").
     - `filename`: Name of the file to read configuration from (if NULL, assumes "xia.ini").
   - **Return Codes:**
     - Various codes indicating potential issues or errors during system configuration loading.
   - **Usage:**
     ```c
     int status;
     status = xiaLoadSystem("handel_ini", "my_config.ini");
     if (status != XIA_SUCCESS) {
         /* ERROR loading configuration file */
     }
     ```

7. **`xiaSaveSystem` Function:**
   - **Purpose:** Saves the current system configuration to the specified file and with the specified format.
   - **Parameters:**
     - `type`: Configuration file type to save (currently only supports "handel_ini").
     - `filename`: Name of the file to save to.
   - **Return Codes:**
     - Various codes indicating potential issues or errors during system configuration saving.
   - **Usage:**
     ```c
     int status;
     /* Set up a valid system */
     status = xiaSaveSystem("handel_ini", "my_config.ini");
     if (status != XIA_SUCCESS) {
         /* ERROR saving system configuration */
     }
     ```

These functions provide capabilities for managing runs, reading run data, performing special runs, and handling system configurations in a DSP system. Integration of these functions would depend on the

 specific requirements of the application using the DSP system.

 The provided code snippets describe routines related to logging and error reporting in Handel. Let's go through each function:

1. **`xiaEnableLogOutput` Function:**
   - **Purpose:** Enables logging to the output stream as configured by `xiaSetLogOutput`.
   - **Return Codes:**
     - XIA_MD: Error reported by the MD routine called by Handel.
   - **Usage:**
     ```c
     int status;
     status = xiaInitHandel();
     if (status != XIA_SUCCESS) {
         /* ERROR initializing Handel */
     }
     /* This call is redundant since logging is enabled by default. */
     status = xiaEnableLogOutput();
     if (status != XIA_SUCCESS) {
         /* ERROR enabling log output */
     }
     ```

2. **`xiaSuppressLogOutput` Function:**
   - **Purpose:** Stops log output from being written to the current stream.
   - **Return Codes:**
     - XIA_MD: Error reported by the MD routine called by Handel.
   - **Usage:**
     ```c
     int status;
     status = xiaInitHandel();
     if (status != XIA_SUCCESS) {
         /* ERROR initializing Handel */
     }
     status = xiaSuppressLogOutput();
     if (status != XIA_SUCCESS) {
         /* ERROR suppressing log output */
     }
     ```

3. **`xiaSetLogLevel` Function:**
   - **Purpose:** Sets the level of logging that will be reported to the log output stream.
   - **Parameters:**
     - `level`: Level of logging desired.
   - **Return Codes:**
     - XIA_MD: Error reported by the MD routine called by Handel.
   - **Usage:**
     ```c
     int status;
     status = xiaInitHandel();
     if (status != XIA_SUCCESS) {
         /* ERROR initializing Handel */
     }
     status = xiaSetLogLevel(MD_INFO);
     if (status != XIA_SUCCESS) {
         /* ERROR setting log level to MD_INFO */
     }
     ```

4. **`xiaSetLogOutput` Function:**
   - **Purpose:** Sets the output stream for the logging routines.
   - **Parameters:**
     - `filename`: Name of the file to redirect logging messages, or "stdout" or "stderr."
   - **Usage:**
     ```c
     int status;
     status = xiaInitHandel();
     if (status != XIA_SUCCESS) {
         /* ERROR initializing Handel */
     }
     xiaSetLogOutput("my_log.txt");
     ```

5. **`xiaCloseLog` Function:**
   - **Purpose:** Closes the logging stream, effectively closing any open log file and redirecting to stdout.
   - **Usage:**
     ```c
     int status;
     /* ... Other code ... */
     status = xiaCloseLog();
     /* ... Other cleanup code ... */
     ```

6. **`xiaGetErrorText` Function:**
   - **Purpose:** Returns the error text corresponding to a specified error code.
   - **Parameters:**
     - `errorcode`: Error code as returned by other Handel API functions.
   - **Returns:**
     - Error text corresponding to the specified error code.
   - **Usage:**
     ```c
     printf("XIA_PRESET_VALUE_OOR -- %s\n", xiaGetErrorText(XIA_LIVEOUTPUT_OOR));
     printf("DXP_MEMORY_LENGTH -- %s\n", xiaGetErrorText(DXP_MEMORY_LENGTH));
     ```

These functions provide a way to configure and manage the logging behavior in a Handel application. They enable users to control the output stream, log levels, and retrieve error text for debugging purposes.

These code snippets describe routines related to modifying, removing, and managing firmware, modules, and detector channel sets in Handel. Let's go through each function:

1. **`xiaModifyFirmwareItem` Function:**
   - **Purpose:** Modifies a firmware set item.
   - **Parameters:**
     - `alias`: A valid firmware alias.
     - `ptrr`: The PTRR that corresponds to the information to be modified (may be set to NULL).
     - `name`: Name of the value to modify.
     - `value`: Value to change the current setting to, cast to void *.
   - **Return Codes:**
     - XIA_BAD_VALUE: Value is NULL or there is an error with it.
     - XIA_NO_ALIAS: Specified alias does not exist.
     - XIA_BAD_NAME: Specified name is invalid.
   - **Usage:**
     ```c
     int status;
     status = xiaModifyFirmwareItem("firmware1", 0, "dsp", (void *)"d2xr0105.hex");
     if (status != XIA_SUCCESS) {
         /* ERROR Modifying PTRR 0 DSP file name */
     }
     ```

2. **`xiaRemoveFirmware` Function:**
   - **Purpose:** Removes a firmware set from the system.
   - **Parameters:**
     - `alias`: A valid firmware alias.
   - **Return Codes:**
     - XIA_NO_ALIAS: Specified alias does not exist.
   - **Usage:**
     ```c
     int status;
     status = xiaRemoveFirmware("firmware1");
     if (status != XIA_SUCCESS) {
         /* ERROR Removing firmware */
     }
     ```

3. **`xiaNewModule` Function:**
   - **Purpose:** Creates a new module with the specified name.
   - **Parameters:**
     - `alias`: Name of the new module to be added to the system.
   - **Return Codes:**
     - XIA_ALIAS_SIZE: Length of alias exceeds the maximum allowed length.
     - XIA_ALIAS_EXISTS: A module with the specified alias already exists.
     - XIA_NOMEM: Ran out of memory trying to create a new module.
   - **Usage:**
     ```c
     int status;
     status = xiaNewModule("module1");
     if (status != XIA_SUCCESS) {
         /* ERROR Creating new module */
     }
     ```

4. **`xiaAddModuleItem` Function:**
   - **Purpose:** Adds information about the module using name-value pairs.
   - **Parameters:**
     - `alias`: A valid module alias.
     - `name`: Name from the tables corresponding to the information to set.
     - `value`: Value to set the corresponding module information to, cast into a void pointer.
   - **Return Codes:**
     - XIA_BAD_VALUE: Error with the value passed in.
     - XIA_NO_ALIAS: Specified alias does not exist (may refer to module, detector, or firmware alias).
     - XIA_BAD_INTERFACE: Specified interface is invalid.
     - XIA_WRONG_INTERFACE: Specified name is not a valid element of the current interface.
     - XIA_INVALID_DETCHAN: Specified detChan does not exist or is invalid.
     - XIA_BAD_TYPE: Internal error. Contact XIA.
     - XIA_BAD_CHANNEL: Specified physical detector channel is invalid.
   - **Usage:**
     ```c
     int status;
     int chan0alias = 0;
     unsigned int epp_address = 0x378;
     unsigned int num_channels = 1;
     double chan0gain = 1.0;
     status = xiaAddModuleItem("module1", "module_type", (void *)"dxpx10p");
     if (status != XIA_SUCCESS) {
         /* ERROR Adding module_type */
     }
     /* ... Other items added ... */
     ```

5. **`xiaModifyModuleItem` Function:**
   - **Purpose:** Modifies a module item.
   - **Parameters:**
     - `alias`: A valid module alias.
     - `name`: Name of the value to modify.
     - `value`: Value to change the current setting to, cast into a void pointer.
   - **Return Codes:**
     - XIA_NO_MODIFY: Specified name cannot be modified.
     - XIA_BAD_VALUE: Error with the value passed in.
     - XIA_NO_ALIAS: Specified alias does not exist.
     - XIA_INVALID_DETCHAN: Specified detChan does not exist or is invalid.
     - XIA_BAD_TYPE: Internal error. Contact XIA.
     - XIA_BAD_CHANNEL: Specified physical detector channel is invalid.
   - **Usage:**
     ```c
     int status;
     status = xiaModifyModuleItem("module1", "firmware_set_all", (void *)"new_firmware");
     if (status != XIA_SUCCESS) {
         /* ERROR Modifying firmware_set_all */
     }
     ```

6. **`xiaRemoveModule` Function:**
   - **Purpose:** Removes a module from the system.
   - **Parameters:**
     - `alias`: A valid module alias.
   - **Return Codes:**
     - XIA_NO_ALIAS: Specified alias does not exist.
   - **Usage:**
     ```c
     int status;
     status = xiaRemoveModule("module1");
     if (status != XIA_SUCCESS) {
         /* ERROR Removing module */
     }
     ```

7. **`xiaAddChannelSetElem` Function:**
   - **Purpose:** Adds a detChan to a detector channel set.
   - **Parameters:**
     - `detChan`: Detector channel set to, if necessary, create and add newChan to.
     - `newChan`: Existing detector channel (or detector channel set) to add to detChan.
   - **Return Codes:**
     - XIA_INVALID_DETCHAN: newChan doesn't exist yet.
     - XIA_BAD_VALUE: Internal Handel error. Contact XIA.
     - XIA_BAD_TYPE: Internal Handel error. Contact XIA.
   - **Usage:**
     ```c
     int status;
     status = xiaAddChannelSetElem(1, 0);
     if (status != XIA_SUCCESS) {
         /* ERROR Adding detChan 0 to detector channel set 1 */
     }
     ```

8. **`xiaRemoveChannelSetElem` Function:**
   - **Purpose:** Removes a channel from a detector channel set.
   - **Parameters:**
     - `detChan`: Detector channel number of the set that contains chan.
     - `chan`: Detector channel to remove from detChan.
   - **Return Codes:**
     - XIA_INVALID_DETCHAN: Specified detChan(s) are invalid.
   - **Usage:**
     ```c
     int status;
     status = xiaRemoveChannelSetElem(0, 1);
     if (status != XIA_SUCCESS) {
         /* ERROR Removing detChan */
     }
     ```

9. **`xiaRemoveChannelSet` Function:**
   - **Purpose:** Removes a detector channel set.
   - **Parameters:**
     - `detChan`: A valid detector channel set to be removed.


   - **Return Codes:**
     - XIA_WRONG_TYPE: Specified detChan is not a detector channel set.
     - XIA_INVALID_DETCHAN: Specified detChan is invalid.
     - XIA_BAD_TYPE: Internal Handel error. Contact XIA.
   - **Usage:**
     ```c
     int status;
     status = xiaRemoveChannelSet(0);
     if (status != XIA_SUCCESS) {
         /* ERROR Removing detector channel set (detChan = 0) */
     }
     ```

These functions provide a way to modify, remove, and manage firmware, modules, and detector channel sets in a Handel application. They allow for flexibility in configuring and updating the system.


# XMAP API

Certainly! Below is a summary of the XMAP documentation on .ini files and related concepts:

### .ini Files

The .ini file is crucial for system configuration and is divided into categories: detector, firmware, hardware, and acquisition values.

#### [detector definitions]
- **alias:** Human-readable name for a physical detector.
- **number_of_channels:** Integer describing the number of detector elements.
- **type:** Detector type, supporting "reset" and "rc_feedback."
- **type_value:** For reset detectors, the reset delay time; for rc_feedback, the RC decay constant.
- **channel{n}_gain:** Preamplifier gain for detector element n in mV/keV.
- **channel{n}_polarity:** Polarity of detector element n ("+" or "pos," "-" or "neg").

#### [firmware definitions]
- **alias:** Human-readable name for the Firmware Definition Database (FDD) file.
- **filename:** Valid path to the FDD file.
- **fdd_tmp_path:** Valid path to a temporary directory for extracting firmware files.

#### [default definitions]
- Acquisition values for each channel; auto-generated by Handel.

#### [module definitions]
- Each xMAP module has a block specifying the mapping of channels to firmware, acquisition values, and detector channels.
- **alias:** Human-readable name for the module.
- **module_type:** Always set to xmap.
- **number_of_channels:** Always set to 4.
- **interface:** Always set to pxi.
- **pci_bus/pci_slot:** PCI bus and slot information.
- **channel{n}_alias:** Global index for channel n (detChan).
- **channel{n}_detector:** Associates channel n with a detector element.
- **firmware_set_chan{n}:** Assigns an FDD file to module channel n.

### FDD Files

- FDD files store firmware for the xMAP's specialized processors.
- xMAP has 4 processors that require programming.

### detChans

- Global IDs assigned to xMAP channels.
- Special value -1 represents all detChans in the system.

### Special Note

- Some routines accept detChan -1 for system-wide operations.
- Example loop for xiaBoardOperation (apply, mapping_pixel_next) for each module.

If you have specific questions or need further clarification on any section, feel free to ask!

Certainly! Here's a breakdown of the MCA (Multi-Channel Analyzer) Data Acquisition section of the XMAP documentation:

### Setting up Logging
- **xiaSetLogLevel:** Set the logging level (e.g., MD_DEBUG).
- **xiaSetLogOutput:** Set the log output file (e.g., "handel.log").
- **xiaCloseLog():** Release log file handle and redirect logging to stdout.

### Initializing Handel
- **xiaInit:** Initialize Handel using an .ini file (e.g., "xmap.ini").
- **xiaStartSystem():** Prepare Handel for data acquisition and hardware for communication.

### Configuring Data Acquisition
- Configure acquisition values using **xiaSetAcquisitionValues()** and **xiaGetAcquisitionValues().**
- Common values to optimize:
  - peaking_time
  - dynamic_range
  - trigger_threshold
  - calibration_energy
- Example:
  ```c
  double pt = 16.0;       /* microseconds */
  double thresh = 1000.0;  /* eV */
  double calib = 5900.0;   /* eV */
  double range = 47200.0;  /* eV */

  CHECK_ERROR(xiaSetAcquisitionValues(-1, "peaking_time", &pt));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "trigger_threshold", &thresh));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "calibration_energy", &calib));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "dynamic_range", &range));
  ```

### Run Control
- **xiaStartRun() and xiaStopRun():** Start and stop MCA run, respectively.
- **xiaGetRunData():** Retrieve MCA histogram as an array of unsigned long integers.

### Preset Runs
- Support preset run types: realtime, energy livetime, events, and triggers.
- Example:
  ```c
  double preset_realtime = 20.0;
  double preset_type = XIA_PRESET_FIXED_REAL;
  int ignored = 0;
  int n_channels_done;
  unsigned long run_active;

  CHECK_ERROR(xiaSetAcquisitionValues(-1, "preset_type", &preset_type));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "preset_value", &preset_realtime));
  CHECK_ERROR(xiaBoardOperation(-1, "apply", &ignored));
  CHECK_ERROR(xiaStartRun(-1, 0));

  // Wait for run completion
  ```

### SCA Settings
- Set the number of SCA (Single Channel Analyzer) regions and their limits.
- Retrieve SCA values after the run has stopped using **xiaGetRunData().**

### Cleanup
- **xiaExit():** Last operation to be called to release resources. To use Handel again, call xiaInit().

Feel free to ask if you have specific questions or need further clarification on any part!

Certainly! Here's a structured output with code snippets and additional examples:

---

### **Mapping Mode in xMAP Documentation**

#### **1. Switching Modes:**
To activate mapping mode, set "mapping_mode" to 1.0; MCA (1.0), SCA (2.0), and List (3.0) modes are supported.

```c
double mappingMode = 1.0;
CHECK_ERROR(xiaSetAcquisitionValues(-1, "mapping_mode", &mappingMode));
```

Return to normal MCA mode by setting "mapping_mode" to 0.0.

```c
double normalMode = 0.0;
CHECK_ERROR(xiaSetAcquisitionValues(-1, "mapping_mode", &normalMode));
```

#### **2. Setting Parameters:**
- **MCA Mode:**
  Define the number of bins in the spectrum for MCA mode.

  ```c
  double nBins = 4096.0;
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "number_mca_channels", &nBins));
  ```

- **SCA Mode:**
  Specify the number of ROIs and their bounds for SCA mode.

  ```c
  double nSCAs = 2.0;
  double sca0Lo = 100.0, sca0Hi = 1000.0;
  double sca1Lo = 2000.0, sca1Hi = 2010.0;
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "number_of_scas", &nSCAs));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "sca0_lo", &sca0Lo));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "sca0_hi", &sca0Hi));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "sca1_lo", &sca1Lo));
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "sca1_hi", &sca1Hi));
  ```

- **List Mode:**
  Choose a variant for List mode.

  ```c
  double listModeVariant = 1.0;  // Energy plus SYNC count
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "list_mode_variant", &listModeVariant));
  ```

#### **3. Advanced Configurations:**
- **Automatic Pixel Count:**
  Determine the number of pixels per buffer automatically.

  ```c
  double nMapPixelsPerBuffer = -1.0;
  CHECK_ERROR(xiaSetAcquisitionValues(-1, "num_map_pixels_per_buffer", &nMapPixelsPerBuffer));
  ```

  Retrieve the actual number of mapping pixels per buffer.

  ```c
  double actualMapPixelsPerBuffer = 0.0;
  CHECK_ERROR(xiaGetAcquisitionValues(0, "num_map_pixels_per_buffer", &actualMapPixelsPerBuffer));
  ```

#### **4. Run Management:**
- **Start and Stop Run:**
  Start and stop the run using xiaStartRun() and xiaStopRun().

  ```c
  CHECK_ERROR(xiaStartRun(-1, 0));
  // ... Data acquisition ...
  CHECK_ERROR(xiaStopRun(-1));
  ```

- **Monitoring Buffer Status:**
  Monitor buffer status and read full buffers.

  ```c
  unsigned short isFull = 0;
  while (isFull == 0) {
      CHECK_ERROR(xiaGetRunData(0, "buffer_full_a", &isFull));
      // Sleep for a short time here using a routine like Sleep() on win32
  }
  ```

#### **5. List-mode Parsing:**
Parsing List-mode data involves special considerations.

Example of parsing List-mode buffer:

```c
// ... List-mode parsing code sample (see provided documentation for full code) ...
```

#### **6. Mapping Tips:**
- **Designate Mapping Channel:**
  Designate one detChan per module as the "mapping channel."

- **Cache Buffer Length:**
  Cache the mapping buffer length; it doesn't change once the run is active.

- **Check for Buffer Overruns:**
  Check for buffer overruns to avoid data reconstruction issues.

---

The documentation emphasizes best practices, configuration details, and advanced techniques to ensure effective utilization of mapping mode in xMAP. Developers can refer to this comprehensive guide for a thorough understanding of the mapping capabilities and optimization strategies.

### **Acquisition Values in xMAP Documentation**

This section provides an overview of acquisition values for use with `xiaGetAcquisitionValues()` and `xiaSetAcquisitionValues()` in xMAP. The following lists essential acquisition values and their descriptions:

#### **Filter Settings:**

1. **Peaking Time:**
   - `peaking_time`: Peaking time of the energy filter in microseconds.

2. **Trigger Filter:**
   - `trigger_threshold`: Trigger filter threshold in eV.

3. **Baseline Filter:**
   - `baseline_threshold`: Baseline filter threshold in eV.

4. **Energy Filter:**
   - `energy_threshold`: Energy filter threshold in eV.

5. **Gap Time:**
   - `gap_time`: Gap time of the energy filter in microseconds (read-only).

6. **Trigger Filter Peaking Time:**
   - `trigger_peaking_time`: Peaking time of the trigger filter in microseconds.

7. **Trigger Filter Gap Time:**
   - `trigger_gap_time`: Gap time of the trigger filter in microseconds.

8. **Baseline Averaging:**
   - `baseline_average`: Number of samples averaged for the baseline.

9. **Peak Sample Offset:**
   - `peak_sample_offset{N}`: Peak sampling time offset constant for decimation N in microseconds.

10. **Peak Interval Offset:**
    - `peak_interval_offset{N}`: Peak interval time offset constant for decimation N in microseconds.

11. **Minimum Gap Time:**
    - `minimum_gap_time`: Minimum gap time for the energy filter in microseconds.

12. **Maximum Peak Width:**
    - `maxwidth`: Maximum peak width for pile-up inspection in microseconds.

#### **Gain Settings:**

13. **Dynamic Range:**
    - `dynamic_range`: Energy range corresponding to 40% of the total ADC range in eV.

14. **Calibration Energy:**
    - `calibration_energy`: Calibration energy in eV.

15. **ADC Percent Rule:**
    - `adc_percent_rule`: Percent of ADC used for a single step with energy equal to the calibration energy.

16. **Preamp Gain:**
    - `preamp_gain`: Preamplifier gain in mV / keV.

#### **Detector Settings:**

17. **Detector Polarity:**
    - `detector_polarity`: Input signal polarity, specified as "+", "-", "pos", or "neg".

18. **Reset Delay:**
    - `reset_delay`: Time to wait after the detector resets before processing the input signal in microseconds.

#### **MCA Data Acquisition:**

19. **Number of MCA Channels:**
    - `number_mca_channels`: Number of bins in the MCA spectrum.

20. **MCA Bin Width:**
    - `mca_bin_width`: Width of an individual bin in the MCA in eV.

21. **Preset Run Type:**
    - `preset_type`: Set the preset run type (refer to `handel_constants.h`).

22. **Preset Value:**
    - `preset_value`: Number of counts or time (in seconds) for preset run types other than `XIA_PRESET_NONE`.

#### **SCA Data Acquisition:**

23. **Number of SCAs:**
    - `number_of_scas`: Sets the number of SCAs.

24. **SCA Limits:**
    - `sca{N}_[lo|hi]`: SCA limit (low or high) for SCA N specified as a bin number.

#### **Mapping Mode:**

25. **Mapping Mode Toggle:**
    - `mapping_mode`: Toggles between mapping modes (0.0 = disabled, 1.0 = MCA mapping, 2.0 = SCA mapping, 3.0 = List mode).

26. **Total Map Pixels:**
    - `num_map_pixels`: Total number of pixels to acquire in the next mapping run.

27. **Pixels per Buffer:**
    - `num_map_pixels_per_buffer`: Number of pixels stored in each buffer during a mapping run.

28. **Logic Polarity:**
    - `input_logic_polarity`: Sets the polarity of the logic signal connected via the front panel LEMO.

29. **Gate Master, Sync Master, LBUS Master:**
    - `gate_master`, `sync_master`, `lbus_master`: Configuration for master modules in GATE, SYNC, and LBUS modes.

30. **Pixel Advance Mode:**
    - `pixel_advance_mode`: Sets the pixel advance mode for mapping data acquisition.

31. **Synchronous Run:**
    - `synchronous_run`: Enables synchronous data acquisition run.

32. **Buffer Clear Size:**
    - `buffer_clear_size`: Specifies the buffer clear size during the "board_done" operation in mapping mode.

33. **List Mode Variant:**
    - `list_mode_variant`: List mode variant to acquire data with.

#### **Run Data:**

34. **Run Status:**
    - `run

_active`: Current run status for the specified channel.

35. **MCA Data:**
    - `mca_length`, `mca`, `module_mca`: MCA data information.

36. **Baseline Data:**
    - `baseline_length`, `baseline`: Baseline data information.

37. **Statistics:**
    - Various statistics like `runtime`, `trigger_livetime`, `livetime`, `input_count_rate`, etc.

38. **SCA Data:**
    - `max_sca_length`, `sca_length`, `sca`: SCA data information.

39. **Mapping Mode Data:**
    - Various parameters such as `buffer_len`, `buffer_full_a`, `buffer_a`, `current_pixel`, etc.

#### **Board Operations:**

40. **Apply Changes:**
    - `apply`: Apply recent acquisition value changes to the firmware.

41. **Buffer Operations (Mapping):**
    - `buffer_done`, `mapping_pixel_next`, `buffer_switch`: Signal buffer completion, advance to the next pixel, and manually switch buffer.

---

This comprehensive list provides a detailed reference for developers using xMAP, covering various aspects of acquisition values, run data, SCA data, mapping mode, and board operations. Developers can utilize this information for effective configuration and data acquisition in their applications.


