
import numpy as np
import os
import collections 
import sys

dtype = np.dtype([
    ("channel", np.ushort),
    ("eventID", np.dtype('>I')),
    ("time", np.dtype('>L')),
    ("trace", np.ushort, 8192),
    ("EEEE", np.ushort)
])
dtype2 = np.dtype([
    ("channel", np.ushort),
    ("eventID", np.dtype('>I')),
    ("time", np.dtype('>L')),
    ("trace", np.ushort, 8192)
])

# print(sys.argv)

if(len(sys.argv) != 3): 
    print("Correct Usage:\npython3 listMode_11_ToCSV.py [input_file] [output_file]")
    sys.exit(3)


inFile = sys.argv[1]
outFile = sys.argv[2]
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
    fullData.append(np.fromfile(f, dtype=dtype, count=65534)[['channel','eventID','time','trace']])


data = np.empty(65534*(len(fullData)-1)+len(fullData[-1]),dtype=dtype2)
i=0
while fullData:
    data[65534*i:65534*i + len(fullData[0])] = fullData[0]
    i+=1
    fullData.popleft()


import pandas as pd
df = pd.DataFrame()

# pyarrow doesn't support byte-swapped arrays, and pandas doesn't support casting 2D arrays to columns.
# Otherwise I'd do this all at once but instead everything needs a custom management :(
df['channel'] = data['channel']
df['eventID'] = data['eventID'].astype(np.dtype('=H'))
df['time'] = data['time'].astype(np.dtype('=L'))
df['time'] *= 2e-8
df['trace'] = pd.Series(data['trace'].tolist())

df.to_feather(outFile)
