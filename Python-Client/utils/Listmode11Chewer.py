
# Ben Waters | CSM SALER Research | 8/27/2024
# credit to connor and drew for shoing me how to do all of this and writting a good protion of these function

import os
import numpy as np
import pandas as pd
import sys
import collections
from scipy.signal import lfilter
import struct

def parse_binary_header(file_path):
    header_dict = {}

    try:
        with open(file_path, 'rb') as file:
            # Read the first 256 words (assuming each word is 4 bytes long)
            data = file.read(256 * 4)

            # Convert the binary data into a list of 32-bit integers (words)
            words = struct.unpack('<256I', data)

            # Now, interpret each 32-bit word as two 16-bit unsigned shorts
            shorts = []
            for word in words:
                # Unpack the 32-bit word into two 16-bit unsigned shorts
                low_short = word & 0xFFFF
                high_short = (word >> 16) & 0xFFFF
                shorts.extend([low_short, high_short])

            # Populate the dictionary with the appropriate values
            header_dict['Header Tag Word 0'] = hex(shorts[0])
            header_dict['Header Tag Word 1'] = hex(shorts[1])
            header_dict['Buffer Header Size'] = shorts[2]
            header_dict['Mapping Mode'] = shorts[3]
            header_dict['Run Number'] = shorts[4]
            header_dict['Sequential Buffer Number'] = (shorts[5], shorts[6])
            header_dict['BufferID'] = shorts[7]
            header_dict['Number of Events in buffer'] = shorts[8]
            header_dict['Starting Event Number'] = (shorts[9], shorts[10])
            header_dict['Module #'] = shorts[11]
            header_dict['AMREV'] = shorts[12]
            header_dict['CODEREV'] = shorts[13]
            header_dict['CODEVAR'] = shorts[14]
            header_dict['SYSREV'] = shorts[15]
            header_dict['SYSVAR'] = shorts[16]
            header_dict['FIPPIREV'] = shorts[17]
            header_dict['FIPPIVAR'] = shorts[18]
            header_dict['Sampling Interval'] = shorts[19]
            header_dict['Trace Length'] = shorts[20]
            header_dict['Trace Type'] = shorts[21]
            header_dict['Trigger Position'] = shorts[22]
            header_dict['Reserved 23-24'] = (shorts[23], shorts[24])
            header_dict['Total number of words in buffer'] = (shorts[25], shorts[26])
            header_dict['Reserved 27-31'] = tuple(shorts[27:32])
            header_dict['SETSTJDAC'] = tuple(shorts[32:64])
            header_dict['List-mode variant'] = shorts[64]
            header_dict['Words per Event'] = shorts[65]
            header_dict['Number of Events in buffer (repeated)'] = shorts[66]
            header_dict['POLARITY'] = shorts[67]
            header_dict['DECIMATION'] = shorts[68]
            header_dict['BLFILTERLEN'] = shorts[69]
            header_dict['SLOWLEN'] = shorts[70]
            header_dict['SLOWGAP'] = shorts[71]
            header_dict['PEAKINT'] = shorts[72]
            header_dict['PEAKMODE'] = shorts[73]
            header_dict['PEAKSAM'] = shorts[74]
            header_dict['FASTLEN'] = shorts[75]
            header_dict['FASTGAP'] = shorts[76]
            header_dict['MAXWIDTH'] = shorts[77]
            header_dict['Reserved 78-79'] = (shorts[78], shorts[79])
            header_dict['BANK0CHANENA'] = shorts[80]
            header_dict['BANK1CHANENA'] = shorts[81]
            header_dict['BANK2CHANENA'] = shorts[82]
            header_dict['BANK3CHANENA'] = shorts[83]
            header_dict['BANK0TRACETRIG'] = shorts[84]
            header_dict['BANK1TRACETRIG'] = shorts[85]
            header_dict['BANK2TRACETRIG'] = shorts[86]
            header_dict['BANK3TRACETRIG'] = shorts[87]
            header_dict['BANK0ADCGAIN'] = shorts[88]
            header_dict['BANK1ADCGAIN'] = shorts[89]
            header_dict['BANK2ADCGAIN'] = shorts[90]
            header_dict['BANK3ADCGAIN'] = shorts[91]
            header_dict['BANK0ADCNYQ'] = shorts[92]
            header_dict['BANK1ADCNYQ'] = shorts[93]
            header_dict['BANK2ADCNYQ'] = shorts[94]
            header_dict['BANK3ADCNYQ'] = shorts[95]
            header_dict['STJZERO'] = tuple(shorts[96:128])
            header_dict['THRESHOLD'] = tuple(shorts[128:160])
            header_dict['SLOWTHRESH'] = tuple(shorts[160:192])
            header_dict['RCTAU'] = tuple(shorts[192:224])
            header_dict['RCTAUFRAC'] = tuple(shorts[224:256])

    except Exception as e:
        print(f"An error occurred: {e}")

    return header_dict

def listmode_11_dataframe(inFile):
    TRACELEN = 0
    headerSpacing = 0

    if not os.path.isfile(inFile):
        print(f"Input file '{inFile}' does not exist!")
        sys.exit(1)

    # TRACELEN and header spacing are in the file header, so I suppose I should get them (yes you should drew)
    # TRACELEN is word 20, header spacing is word 8
    # WORDS ARE 2 BYTES
    with open(inFile, "rb") as tempF:
        tempF.seek(20 * 2, 0)  # 20 words from beginning of file
        TRACELEN = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
        tempF.seek(8 * 2, 0)  # 8 words from beginning of file
        headerSpacing = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
    print("TRACELEN:", TRACELEN, "Initial HEADER SPACING:", headerSpacing)

    dtype1 = np.dtype([
        ("EEEE", np.ushort),
        ("channel", np.ushort),
        ("eventID", np.ushort, 2),
        ("time", np.ushort, 4),
        ("trace", np.ushort, TRACELEN),
        # ("EEEE", np.ushort)
    ])
    dtype2 = np.dtype([
        ("channel", np.ushort),
        ("eventID", np.ushort, 2),
        ("time", np.ushort, 4),
        ("trace", np.ushort, TRACELEN)
    ])

    f = open(inFile, "rb")

    # read in the data, with variable header spacing
    fullData = collections.deque()
    spacings = np.array([])
    exit = False
    while True:
        temp = 0
        f.seek(8 * 2, 1)  # seek to new header spacing
        try:
            headerSpacing = np.fromfile(f, dtype=np.ushort, count=1)[0]
        except IndexError:  # EOF
            break
        #print(f'HEADER SPACING: {headerSpacing}')
        while temp != b'\xee\xee':
            temp = f.read(2)
            if temp == b'':  # EOF
                exit = True
                break
        if exit:
            break
        f.seek(-2, 1)
        fullData.append(np.fromfile(f, dtype=dtype1, count=headerSpacing)[['channel', 'eventID', 'time', 'trace']])
        spacings = np.append(spacings, headerSpacing)
    spacings = spacings.astype(int)
    data = np.empty(np.sum(spacings), dtype=dtype2)

    i = 0
    processed = 0
    while fullData:
        # data[headerSpacing*i:headerSpacing*i + len(fullData[0])] = fullData[0]
        data[processed:processed + len(fullData[0])] = fullData[0]
        processed += spacings[i]
        i += 1
        fullData.popleft()


    df = pd.DataFrame()

    # pyarrow doesn't support byte-swapped arrays, and pandas doesn't support casting 2D arrays to columns.
    # Otherwise I'd do this all at once but instead everything needs a custom management :(

    # Channel is easy, no change
    df['channel'] = data['channel']

    # Event ID is 2 ushorts with the second ushort the most significant word and the first the least.
    df['eventID'] = np.left_shift(data['eventID'][:, 1], 16, dtype=np.uint32) + data['eventID'][:, 0]

    # Time is similar but is in ushorts ABCD and should be DCBA
    # Also, it's in units of 20 ns since run start, so the last step converts it to seconds
    df['time'] = (
            np.left_shift(data['time'][:, 3], 16 * 3, dtype=np.uint64)
            + np.left_shift(data['time'][:, 2], 16 * 2, dtype=np.uint64)
            + np.left_shift(data['time'][:, 1], 16 * 1, dtype=np.uint32)
            + data['time'][:, 0]
    )
    df['time'] = np.multiply(df['time'], 2e-8, casting='safe')

    # Trace is TRACELEN (8192, I hope) ushorts, no weirdness here EXCEPT that pandas doesn't take 2D arrays, convert to series
    df['trace'] = pd.Series(data['trace'].tolist())

    return df

def PZ(wfs, pz):
    assert (pz != 0)

    rc = 1 / np.exp(1 / pz)
    num, den = [1, -1], [1, -rc]
    wfs = lfilter(den, num,
                  wfs)  # This allocates another whole array's worth of memory, which isnt ideal. Can this be made part of the same convolution as above to save CPU and RAM? - not for cumsum method

    return wfs

def trapezoidKernel(rise, flat, fall):
    kernel = np.zeros(rise + flat + fall)
    kernel[:rise] = 1 / rise
    kernel[rise + flat:] = -1 / fall
    return kernel


def trapezoidalFilter(wfs, rise, flat, fall=-1):
    if fall == -1:
        fall = rise  # make it symmetric if fall time is not given

    kernel = trapezoidKernel(rise, flat, fall)
    npad = int((rise + flat + fall) / 2)
    if len(np.shape(wfs)) == 1:
        trap = np.convolve(wfs, kernel, "same")
        _pad_in_place(trap, npad, 0)
    else:
        trap = np.zeros_like(wfs)
        for i, wf in enumerate(wfs):
            trap[i, :] = np.convolve(wf, kernel, "same")
            _pad_in_place(trap[i], npad, 0)

    return trap


def _pad_in_place(npArray, shiftLength, padValue=0):
    """
    replacement for np.pad(npArray, ((npad, 0)), mode='constant')[:-npad] - shifts an array without allocating additional memory. The shifted values are filled with the given padValue or 0 by default
    WARNING: only works for shifting the array to the right and prepending values.
    """
    npArray[shiftLength:] = npArray[:-shiftLength]
    npArray[:shiftLength] = padValue


def get_pulse_height(pulse, rise=60, flat=30, fall=60):
    trap_length = rise + flat + fall

    decay_time = 280
    pzc = PZ(pulse, decay_time)
    trap1 = trapezoidalFilter(pzc, rise, flat, fall)  # first pass
    trap2 = trapezoidalFilter(trap1, rise, flat, fall)  # second pass

    # find center of trapezoid
    trap2_min = np.argmin(trap2)
    trap2_max = np.argmax(trap2)
    trap1_end = trap2_max + ((trap2_min - trap2_max) / 2)
    trap1_start = trap1_end - trap_length

    trap_center = int(trap1_start + trap_length / 2)
    pulse_height = trap1[trap_center]

    return pulse_height


if __name__ == "__main__":
    # needs to be on my desktop
    path = "../../data_fast/SharedFiles/Be7_Ta_PR_Mask_listmode_ben/d/Ben_Visit_Listmode_Be7_7_22_2024/Overnight"
    files = os.listdir(path)
    filepaths = [path + "/" + item for item in files]
    savedir = '7_22_2024_LM11_PulseAnalysis'
    savepaths = [savedir + "/" + filename.rsplit('.', 1)[0] + ".csv" for filename in files]

    num_files = len(filepaths)
    for i, (file) in enumerate(filepaths):
        print(f"Starting {file} \n in-progress( {i+1} of {num_files}))")

        print("Reading the Header")
        header = parse_binary_header(file)

        print("Reading in file to Dataframe... ")

        df = listmode_11_dataframe(file)

        print("Processing Pulses... ")

        bank1 = header['BANK0ADCGAIN']  # they are all the same in these files
        ADCGAIN = 0.5 * 10 ** ((bank1 - 5) / 20)

        # Normalize the traces and calculate the heights
        df['trace'] = df['trace'].apply(lambda trace: trace - np.mean(trace[:200]))
        df['height'] = df['trace'].apply(get_pulse_height)
        df['height_mV'] = df['height'] / ADCGAIN

        # Reset index
        df.reset_index(drop=True, inplace=True)

        # drop the traces for memory use
        df.drop(columns=['trace'], inplace=True)

        threshold_mV = 3

        # Function to calculate multiplicity for each event
        def calculate_multiplicity(event_df, threshold):
            return (event_df['height_mV'] > threshold).sum()

        multiplicities = df.groupby('eventID').apply(calculate_multiplicity, threshold=threshold_mV)

        df['multiplicity'] = df['eventID'].map(multiplicities)

        # List of channels to remove
        bad_channels = [6, 27]

        # Filter the DataFrame to exclude the bad channels
        df_filtered = df[~df['channel'].isin(bad_channels)]

        # Calculate how many events have a multiplicity of 1
        multiplicity_1_count = df_filtered[df_filtered['multiplicity'] == 1]['eventID'].nunique()
        multiplicity_2_count = df_filtered[df_filtered['multiplicity'] >= 2]['eventID'].nunique()

        print(f"Number of events with multiplicity 1: {multiplicity_1_count}")
        print(f"Number of events with multiplicity >= 2: {multiplicity_2_count}")

        df_filtered.to_csv(savepaths[i], index=False)
        print(f"Saved to {savepaths[i]}")

    print("Operation Complete")
















