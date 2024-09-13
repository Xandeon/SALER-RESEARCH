# Author: Drew Marino/Connor Bray
# Date: 12 March 2024
# Purpose: Convert binary files from XIA list-mode 11 into a pandas dataframe
# and save compressed as .feather
# Requirements: pyarrow, numpy, pandas
import numpy as np
import os
import collections
import sys


TRACELEN = 8192 # yeah, yeah, I could get this from the actual header...
headerSpacing = 0

# print(sys.argv)

if(len(sys.argv) != 3):
    print("Correct Usage:\npython3 listMode_11_to_feather.py [input_file] [output_file]")
    sys.exit(3)


inFile = sys.argv[1]
outFile = sys.argv[2]

# TRACELEN and header spacing are in the file header, so I suppose I should get them
# TRACELEN is word 20, header spacing is word 8
# WORDS ARE 2 BYTES
with open(inFile, "rb") as tempF:
    tempF.seek(20*2, 0) # 20 words from beginning of file
    TRACELEN = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
    tempF.seek(8*2, 0) # 8 words from beginning of file
    headerSpacing = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
print("TRACELEN:", TRACELEN, "HEADER SPACING:", headerSpacing)


dtype = np.dtype([
    ("channel", np.ushort),
    ("eventID", np.ushort, 2),
    ("time", np.ushort, 4),
    ("trace", np.ushort, TRACELEN),
    ("EEEE", np.ushort)
])
dtype2 = np.dtype([
    ("channel", np.ushort),
    ("eventID", np.ushort, 2),
    ("time", np.ushort, 4),
    ("trace", np.ushort, TRACELEN)
])

f = open(inFile, "rb")

if not os.path.isfile(inFile):
    print(f"Input file '{inFile}' does not exist!")
    sys.exit(1)

if os.path.isfile(outFile):
    print(f"Output file '{outFile}' exists!")
    sys.exit(2)

fullData = collections.deque()
exit=False
while True:
    temp = 0
    while temp != b'\xee\xee':
        temp = f.read(2)
        if temp == b'':
            exit=True
            break
    if exit:
        break
    fullData.append(np.fromfile(f, dtype=dtype, count=headerSpacing)[['channel','eventID','time','trace']])


data = np.empty(headerSpacing*(len(fullData)-1)+len(fullData[-1]),dtype=dtype2)
i=0
while fullData:
    data[headerSpacing*i:headerSpacing*i + len(fullData[0])] = fullData[0]
    i+=1
    fullData.popleft()


import pandas as pd
df = pd.DataFrame()

# pyarrow doesn't support byte-swapped arrays, and pandas doesn't support casting 2D arrays to columns.
# Otherwise I'd do this all at once but instead everything needs a custom management :(

# Channel is easy, no change
df['channel'] = data['channel']

# Event ID is 2 ushorts with the second ushort the most significant word and the first the least.
df['eventID'] = np.left_shift(data['eventID'][:, 1], 16, dtype=np.uint32) + data['eventID'][:,0]

# Time is similar but is in ushorts ABCD and should be DCBA
# Also, it's in units of 20 ns since run start, so the last step converts it to seconds
df['time'] = (
    np.left_shift(data['time'][:,3], 16*3, dtype=np.uint64)
    + np.left_shift(data['time'][:,2], 16*2, dtype=np.uint64)
    + np.left_shift(data['time'][:,1], 16*1, dtype=np.uint32)
    + data['time'][:,0]
)
df['time'] = np.multiply(df['time'], 2e-8, casting='safe')

# Trace is TRACELEN (8192, I hope) ushorts, no weirdness here EXCEPT that pandas doesn't take 2D arrays, convert to series
df['trace'] = pd.Series(data['trace'].tolist())

df.to_feather(outFile)
