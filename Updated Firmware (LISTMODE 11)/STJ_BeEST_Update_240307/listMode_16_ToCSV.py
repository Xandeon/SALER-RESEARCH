import numpy as np
import os
import collections 
import sys

dtype = np.dtype([
    ("channel", np.ushort),
    ("status", np.ushort),
    ("energy", np.ushort),
    ("time", np.uint64),
    ("EEEE", np.ushort)
])
dtype2 = np.dtype([
    ("channel", np.ushort),
    ("status", np.ushort),
    ("energy", np.ushort),
    ("time", np.uint64)
])

# print(sys.argv)

if(len(sys.argv) != 3): 
    print("Correct Usage:\npython3 listModeToCSV.py [input_file] [output_file]")
    sys.exit(3)


#inFile = "/home/connor/misc-Large/240124 36TaSTJ/240124_p73e_xray_BN240124_174948_000.bin"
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
    fullData.append(np.fromfile(f, dtype=dtype, count=65534)[['channel','status','energy','time']])


data = np.empty(65534*(len(fullData)-1)+len(fullData[-1]),dtype=dtype2)
i=0
while fullData:
    data[65534*i:65534*i + len(fullData[0])] = fullData[0]
    i+=1
    fullData.popleft()


import pandas as pd
df = pd.DataFrame()
for name in ['channel','status','energy','time']:
    df[name] = data[name]
df['time'] *= 2e-8

df.to_feather(outFile)
