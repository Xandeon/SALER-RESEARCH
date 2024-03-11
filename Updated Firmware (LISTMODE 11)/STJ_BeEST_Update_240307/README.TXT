************************************
README: STJ List-Mode BeEST Update
************************************
This release contains new firmware (FDD) files and an addendum to the list-mode specification.

To use the new list-mode variant 11
1. Copy the included FDD files to your chosen directory
2. Edit your ProSpect initialization (INI) file to point to the new FDD file. 
Search for "[firmware definitions]", and then modify the path after "filename =". 
Alternatively, create a new INI file and select the new FDD file.

As before, the firmware is offered with different decimation values. 
The decimator pre-averages ADC samples acquired at 50 MSPS. 
The decimated stream is used by the slow (energy) filter, which has a length that ranges from 4 to 1024: 
stj_decimated0_45T.fdd -- DECIMATION=0 -- not decimated, so peaking times can from 80 ns to 20.48 us
stj_decimated1_45T.fdd -- DECIMATION=1 -- decimated by 2^1 = 2, so peaking time can range from 160 ns to 40.96 us
stj_decimated2_45T.fdd -- DECIMATION=2 -- decimated by 2^2 = 4, so peaking time can range from 320 ns to 81.92 us