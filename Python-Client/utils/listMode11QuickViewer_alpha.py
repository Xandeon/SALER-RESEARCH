
# Written by Connor Bray 7/23/2024 | CSM - Livermore - BeEST Research

import customtkinter as ctk
import tkinter as tk
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sys
from tkinter import messagebox
import time
from scipy.signal import lfilter
matplotlib.use("Qt5agg")                # need pyqt5 or pyside2

def remainingFileLength(f):
    currentIndex = f.tell()
    f.seek(0, 2)
    fileSize = f.tell()
    f.seek(currentIndex, 0)
    return fileSize - currentIndex

def PZ(wfs, pz):
    assert (pz != 0)

    rc = 1 / np.exp(1 / pz)
    num, den = [1, -1], [1, -rc]
    wfs = lfilter(den, num, wfs)  # This allocates another whole array's worth of memory, which isnt ideal. Can this be made part of the same convolution as above to save CPU and RAM? - not for cumsum method

    return wfs

def trap_cumsum(wfs,shapingTime,gapTime): 
    trap = np.copy(wfs)
    trap[:, shapingTime:] -= wfs[:,:-shapingTime]
    trap[:,(gapTime + shapingTime):] -= wfs[:,:-shapingTime - gapTime]
    trap[:,(shapingTime + gapTime + shapingTime):] += wfs[:,:-shapingTime - gapTime - shapingTime]
    np.cumsum(trap, axis=1, out=trap)
    trap /= shapingTime
    return trap[:,shapingTime+gapTime+shapingTime:]


def startupOrResetData(listMode11Filename):
    existingData = np.full((34,1000000),-1,dtype=np.float64) # An extra row for multiplicity and an extra row for the sumV
    nextIndex = 0
    
    TRACELEN = -1
    headerSpacing = -1
    ADCgain = -1
    with open(listMode11Filename, "rb") as tempF:
        tempF.seek(20*2, 0) # 20 words from beginning of file
        TRACELEN = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
        tempF.seek(8*2, 0) # 8 words from beginning of file
        headerSpacing = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
        tempF.seek(88*2, 0) # 8 words from beginning of file
        ADCgain = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
        tempF.seek(19*2, 0) # 8 words from beginning of file
        samplingRate = np.fromfile(tempF, dtype=np.ushort, count=1)[0]
        samplingRate = int(samplingRate) * 20 * 0.001 # Convert from units of nClocks to us
        
    
    listMode11FileObject = open(listMode11Filename, "rb")

    dtype = np.dtype([
        ("EEEE", np.ushort),
        ("channel", np.ushort),
        ("eventID", np.ushort, 2),
        ("time", np.ushort, 4),
        ("trace", np.ushort, TRACELEN)
    ])
    dtype2 = np.dtype([
        ("channel", np.ushort),
        ("eventID", np.ushort, 2),
        ("time", np.ushort, 4),
        ("trace", np.ushort, TRACELEN)
    ])

    workingData = -1
    filtered = -1

    return existingData, nextIndex, TRACELEN, headerSpacing, ADCgain, samplingRate, listMode11FileObject, dtype, dtype2, workingData, filtered


def updatePlots(existingData, nextIndex, workingData, filtered,  # Internal variables
               listMode11FileObject, headerSpacing, dtype, dtype2, ADCgain, pzPerChannel, shapingTime, gapTime, samplingRate, thresholdPerChannel, # 'Static' controls, that require re-reading the entire file to update
               gradientPerChannel, histRange, gainPerChannel, maxSumVPerChannel, # 'Dynamic' controls, taht can be updated on the fly
               channelToPlot, plotSelection, # Plotting selections
               root,debugLevel = 0): # For debug
    # NOTE: This should not be used for final analysis, because I make several assumptions about the data to speed up the plotting with the intent to show approximate plots for realtime STJ tuning.
    # For example, the way I extract the pulse energy for a channel is by taking the maximum of the filtered pulse. This causes a positive offset, since it always takes the maximum of the noise fluctuations on the flat top, rather than a fixed point within it.
    
    # First check if there is enough more file to load more:
    count = 0 # For debug
    # print(listMode11FileObject.tell())
    while remainingFileLength(listMode11FileObject) > int(headerSpacing)*dtype.itemsize:
        # 1. Read in buffer
        if debugLevel > 0:
            start = time.time_ns()
        
        temp = 0
        exit = False
        while temp != b'\xee\xee':
            temp = listMode11FileObject.read(2)
            if temp == b'':
                exit=True
                break
        if exit:
            break
        listMode11FileObject.seek(-2,1)
        workingData = np.fromfile(listMode11FileObject, dtype=dtype, count=headerSpacing)[['channel','trace']]

        if debugLevel > 0:
            end = time.time_ns()
            print(f"Loading data required {(end-start)/ (10 ** 9):0.3f}s")
        
        # 2. PZ correct and filter buffer
        # TODO: At some point it would be useful to generate a refined trigger time with the bipolar filter method but for right now just taking the maximum is adequate.
        # This could be much faster if I trusted the trigger time of the MPX, since I could then just do a single matrix multiplication. But this is probably still fast enough. 
        if debugLevel > 0:
            start = time.time_ns()
        
        filtered = trap_cumsum(workingData['trace'].astype(np.float64), int(shapingTime/samplingRate), int(gapTime/samplingRate)) # apply the trapezoidal filter
        for i,chan in enumerate(np.unique(workingData['channel'])):
            # plt.plot(filtered[workingData['channel'] == chan][0])
            filtered[workingData['channel'] == chan] = PZ(filtered[workingData['channel'] == chan], int(pzPerChannel[chan]/samplingRate)) # Apply decay time correction (usually these steps are done in the reverse order but they are commutative
            # plt.plot(filtered[workingData['channel'] == chan][0])
            # plt.show()
            # plt.close()

        if debugLevel > 0:
            end = time.time_ns()
            print(f"Filtering data required {(end-start)/ (10 ** 9):0.3f}s")
        
        # 3. Extract useful info from buffer
        if debugLevel > 0:
            start = time.time_ns()

        pulseHeights = np.amax(filtered,axis=1) / (0.5*10**((ADCgain - 5)/20)) # Converting to mV
        pulseHeights = np.reshape(pulseHeights,(-1,len(np.unique(workingData['channel']))))
        tmp = np.copy(pulseHeights)
        for i,chan in enumerate(np.unique(workingData['channel'])):
            tmp[:,i] = tmp[:,i] > thresholdPerChannel[chan]
        multiplicity = np.sum(tmp,axis=1)
        sumV = np.sum(pulseHeights,axis=1)
        
        if debugLevel > 0:
            end = time.time_ns()
            print(f"Extracting useful info took {(end-start)/ (10 ** 9):0.3f}s")
        
        # 4. Append data to existing data (moving the nextIndex pointer accordingly, and wrapping as necesary
        if debugLevel > 0:
            start = time.time_ns()

        remainingBuffer = len(existingData[0]) - nextIndex
        if remainingBuffer > len(multiplicity):
            for i,chan in enumerate(np.unique(workingData['channel'])):
                existingData[chan,nextIndex:nextIndex+len(multiplicity)] = pulseHeights[:,i]
            existingData[32,nextIndex:nextIndex+len(multiplicity)] = sumV
            existingData[33,nextIndex:nextIndex+len(multiplicity)] = multiplicity
            nextIndex += len(multiplicity)
        else:
            for i,chan in enumerate(np.unique(workingData['channel'])):
                existingData[chan,nextIndex:] = pulseHeights[i,:remainingBuffer]
                existingData[chan,:len(multiplicity)-remainingBuffer] = pulseHeights[i,remainingBuffer:]
            existingData[32,nextIndex:] = sumV[:remainingBuffer]
            existingData[32,:len(multiplicity)-remainingBuffer] = sumV[remainingBuffer:]
            existingData[33,nextIndex:] = multiplicity[:remainingBuffer]
            existingData[33,:len(multiplicity)-remainingBuffer] = multiplicity[remainingBuffer:]
            nextIndex += len(multiplicity)-remainingBuffer
            
        if debugLevel > 0:
            end = time.time_ns()
            print(f"Appending to buffer took {(end-start)/ (10 ** 9):0.3f}s")
        # Just for testing
        if count >= 0 and debugLevel > 0:
            break
        else:
            count += 1
    # Then, generate the requested plot
    if debugLevel > 0:
        start = time.time_ns()

    if plotSelection == 0:
        otherV = existingData[32]-existingData[channelToPlot]
        plotData = existingData[channelToPlot] - gradientPerChannel[channelToPlot] * otherV
        plt.close('all')
        fig, ax = plt.subplots()
        fig.set_size_inches(8,5.5)
        nBins = 300
        # print(plotData[existingData[33] == 1])
        plt.hist(plotData[(existingData[33] == 1) & (otherV < maxSumVPerChannel[channelToPlot])],range=histRange,bins=nBins, histtype='step', color='tab:green', label=f'Channel {channelToPlot} Multiplicity = 1')
        # print(plotData[existingData[33] >= 2])
        plt.hist(plotData[(existingData[33] >= 2) & (otherV < maxSumVPerChannel[channelToPlot])],range=histRange,bins=nBins, histtype='step', color='tab:red', label=f'Channel {channelToPlot} Multiplicity >= 2')
        plt.axvline(thresholdPerChannel[channelToPlot], color='black', linestyle='dashed')
        plt.xlim(histRange)
        plt.xlabel("Energy [mV]")
        plt.ylabel(f"Counts / {np.diff(histRange)[0]/nBins:0.2f} mV")
        plt.legend(loc='upper right')
        if gainPerChannel[channelToPlot] > 0:
            def mV2eV(x):
                return x / gainPerChannel[channelToPlot]
            def eV2mV(x):
                return x * gainPerChannel[channelToPlot]
            ax2 = ax.secondary_xaxis("top", functions=(mV2eV,eV2mV))
            ax2.set_xlabel("Energy [eV, approx]")
        canvas = FigureCanvasTkAgg(fig,master=root)
        canvas.draw_idle()
        canvas.get_tk_widget().place(relx=0.33, rely=0.025)
    if plotSelection == 1:
        otherV = existingData[32]-existingData[channelToPlot]
        plotData = existingData[channelToPlot] - gradientPerChannel[channelToPlot] * otherV

        plt.close('all')
        fig, ax = plt.subplots()
        fig.set_size_inches(8,5.5)
        
        plt.scatter(plotData[(histRange[0] < plotData) & (plotData < histRange[1])],otherV[(histRange[0] < plotData) & (plotData < histRange[1])],s=1,lw=0)
        plt.axhline(maxSumVPerChannel[channelToPlot], color='black', linestyle='dashed')
        plt.xlim(histRange)
        plt.xlabel(f"Channel {channelToPlot} Energy [mV]")
        plt.ylabel("Sum of Energy in other channels [mV]")
        canvas = FigureCanvasTkAgg(fig,master=root)
        canvas.draw_idle()
        canvas.get_tk_widget().place(relx=0.33, rely=0.025)
    if plotSelection == 2:
        numTracesToShow = 4
        plt.close('all')
        fig, ax = plt.subplots()
        fig.set_size_inches(8,5.5)
        for i in range(numTracesToShow):
            trace = workingData['trace'].astype(np.float64)[workingData['channel'] == channelToPlot][i]
            times = np.arange(0,len(trace)*samplingRate,samplingRate)
            plt.plot(times,trace,color='tab:blue',lw=1,label=('Raw Trace' if i==0 else None),alpha=(1/(i+1)))
            filteredTrace = filtered[workingData['channel'] == channelToPlot][i]
            times = np.arange(2*shapingTime+gapTime,len(filteredTrace)*samplingRate+2*shapingTime+gapTime,samplingRate)
            plt.plot(times,filteredTrace,color='tab:orange',lw=1,label=('Filtered Trace' if i==0 else None),alpha=(1/(i+1)))
        plt.xlabel(r"Time [\mu s]")
        plt.ylabel("Voltage [ADC]")
        plt.legend(loc='upper right')
        def ADC2mV(x):
            return x / (0.5*10**((ADCgain - 5)/20))
        def mV2ADC(x):
            return x * (0.5*10**((ADCgain - 5)/20))
        ax2 = ax.secondary_yaxis("right", functions=(ADC2mV,mV2ADC))
        ax2.set_ylabel("Voltage [mV]")
        canvas = FigureCanvasTkAgg(fig,master=root)
        canvas.draw_idle()
        canvas.get_tk_widget().place(relx=0.33, rely=0.025)
    if debugLevel > 0:
        end = time.time_ns()
        print(f"Plotting took {(end-start)/ (10 ** 9):0.3f}s")
    return existingData, nextIndex, workingData, filtered


class LabeledEntry(ctk.CTkFrame):
    def __init__(self, parent, label=None, value=None, labelwidth=110, inputWidth=40, validate=None, validatecommand=None, **kwargs):
        super().__init__(parent, **kwargs)

        self.label = ctk.CTkLabel(self, text=label or "", width=labelwidth, fg_color='gray17', anchor="e")
        self.entry = ctk.CTkEntry(self, width=inputWidth,validate=validate, validatecommand=validatecommand)
        if value is not None:
            self.set(value)

        self.grid_columnconfigure(1, weight=1)
        self.label.grid(row=0, column=0, sticky="e")
        self.entry.grid(row=0, column=1, sticky="ew")

    def get(self):
        return self.entry.get()

    def set(self, new_value):
        self.entry.delete(0, "end")
        self.entry.insert(0, str(new_value))

class ctkApp:
        
    def __init__(self):
        # Variables:

        # 'Static'
        # listMode11Filename (string filepath)
        self.listMode11Filename = ''
        # pzPerChannel (32 element array of strictly positive floats) in us
        self.pzPerChannel = np.array([70 for chan in range(32)])
        # shapingTime (strictly positive float) in us
        self.shapingTime = 20 # in us
        # gapTime (strictly positive float) in us
        self.gapTime = 2 # in us
        # thresholdPerChannel (32 element array of strictly positive floats) in mV
        self.thresholdPerChannel = np.array([3 for chan in range(32)]) # in mV

        # 'Dynamic'
        # gradientPerChannel (32 element array of floats) in mV/mV
        self.gradientPerChannel = np.array([-0.0025 for chan in range(32)]) # in mV/mV
        # gainPerChannel (32 element array of strictly positive floats) in mV/eV
        self.gainPerChannel = np.array([29/(17*3.5) for chan in range(32)]) # in mV/eV
        # maxSumVPerChannel (32 element array strictly positive floats) in mV
        self.maxSumVPerChannel = np.array([750 for chan in range(32)]) # in mV
        # histRange two element array, with both elements strictly positive and the second strictly larger than the first) in mV
        self.histRange = [0,60] # in mV
        # channelToPlot (integer in [0-31])
        self.channelToPlot = 0
        # plotSelection (either 0, 1, or 2)
        self.plotSelection = 2

        # Internal
        self.existingData = None
        self.nextIndex = None
        self.TRACELEN = None
        self.headerSpacing = None
        self.ADCgain = None
        self.samplingRate = None
        self.listMode11FileObject = None
        self.dtype = None
        self.dtype2 = None
        self.workingData = None
        self.filtered = None
        self.ready = False
        self.start = False
        self.staticValuesOK = True
        self.dynamicValuesOK = True
        self.changingChannel = False
        self.changedChannel = False





        
        ctk.set_appearance_mode("dark")
        self.root = ctk.CTk()
        self.root.geometry("1200x570+200x200")
        self.root.title("List Mode 11 Quick Data Viewer :tm:")
        self.root.update()

        # A frame to make things look pretty before we draw something
        self.frame = ctk.CTkFrame(master=self.root,
                                  height= self.root.winfo_height()*0.95,
                                  width = self.root.winfo_width()*0.66)#,
                                  #fg_color="darkblue")
        self.frame.place(relx=0.33, rely=0.025)

        # Two main function buttons
        self.updateButton = ctk.CTkButton(master = self.root,
                               text="Update Plot",
                               width=150,
                               height=50,
                               command=self.updatePlot)
        self.updateButton.place(relx=0.175,rely=0.05)
        
        self.reinitButton = ctk.CTkButton(master = self.root,
                               text="(Re) Initialize",
                               width=150,
                               height=50,
                               command=self.reInit)
        self.reinitButton.place(relx=0.025,rely=0.05)

        self.autoUpdateState = ctk.CTkCheckBox(self.root, text = "Auto-update") 
        self.autoUpdateState.place(relx=0.175,rely=0.15)


        # 'Static' Variables
        self.staticFrame = ctk.CTkFrame(master=self.root,
                                  height= self.root.winfo_height()*0.30,
                                  width = self.root.winfo_width()*0.28)
        self.staticFrame.place(relx=0.025, rely=0.20)
        self.staticExplanation = ctk.CTkLabel(master=self.root, text="'Static' Inputs - Reinitialize after modifying to avoid artifacts",fg_color=['gray86', 'gray17'])
        self.staticExplanation.place(relx=0.025, rely=0.20)

        
        self.filePickButton = ctk.CTkButton(master = self.root,
                               text="Select Input File",
                               width=150,
                               height=25,
                               command=self.pickFile)
        self.filePickButton.place(relx=0.030,rely=0.26)
        self.fileNameDisplay = ctk.CTkTextbox(master = self.root,
                               width=150,
                               height=25)
        self.fileNameDisplay.configure(state="disabled")
        # self.fileNameDisplay.insert("0.0", "test")
        self.fileNameDisplay.place(relx=0.175,rely=0.25)
        
        self.pzInput = LabeledEntry(self.root, label="Decay Time [μs]", value=self.pzPerChannel[self.channelToPlot], inputWidth=40, validate="key", validatecommand=self.sanitizeStaticInput)
        self.pzInput.place(relx=0.030,rely=0.32)
        self.pzButton = ctk.CTkButton(master = self.root,
                               text="Apply to all channels",
                               width=150,
                               height=25,
                               command=self.applyPZtoAll)
        self.pzButton.place(relx=0.175,rely=0.32)

        self.shapingInput = LabeledEntry(self.root, label="Shaping Time [μs]", value=self.shapingTime, inputWidth=40, validate="key", validatecommand=self.sanitizeStaticInput)
        self.shapingInput.place(relx=0.030,rely=0.38)

        self.gapInput = LabeledEntry(self.root, label="Gap Time [μs]", value=self.gapTime, inputWidth=40, validate="key", validatecommand=self.sanitizeStaticInput)
        self.gapInput.place(relx=0.175,rely=0.38)

        self.threshInput = LabeledEntry(self.root, label="Threshold [mV]", value=self.thresholdPerChannel[self.channelToPlot], inputWidth=40, validate="key", validatecommand=self.sanitizeStaticInput)
        self.threshInput.place(relx=0.030,rely=0.44)
        self.threshButton = ctk.CTkButton(master = self.root,
                               text="Apply to all channels",
                               width=150,
                               height=25,
                               command=self.applyThreshtoAll)
        self.threshButton.place(relx=0.175,rely=0.44)










        
        self.dynamicFrame = ctk.CTkFrame(master=self.root,
                                  height= self.root.winfo_height()*0.40,
                                  width = self.root.winfo_width()*0.28)
        self.dynamicFrame.place(relx=0.025, rely=0.52)
        self.dynamicExplanation = ctk.CTkLabel(master=self.root, text="'Dynamic' Inputs - Modify anytime, then update the plot",fg_color=['gray86', 'gray17'])
        self.dynamicExplanation.place(relx=0.025, rely=0.52)
        
        self.gradInput = LabeledEntry(self.root, label="Gradient [mV/mV]", value=self.gradientPerChannel[self.channelToPlot], inputWidth=60, validate="key", validatecommand=self.sanitizeDynamicInput)
        self.gradInput.place(relx=0.030,rely=0.57)
        self.gradButton = ctk.CTkButton(master = self.root,
                               text="Apply to all channels",
                               width=150,
                               height=25,
                               command=self.applyGradtoAll)
        self.gradButton.place(relx=0.175,rely=0.57)

        self.gainInput = LabeledEntry(self.root, label="Gain [mV/eV]", value=self.gainPerChannel[self.channelToPlot], inputWidth=60, validate="key", validatecommand=self.sanitizeDynamicInput)
        self.gainInput.place(relx=0.030,rely=0.63)
        self.gainButton = ctk.CTkButton(master = self.root,
                               text="Apply to all channels",
                               width=150,
                               height=25,
                               command=self.applyGaintoAll)
        self.gainButton.place(relx=0.175,rely=0.63)
        
        
        self.maxVInput = LabeledEntry(self.root, label="Max sumV [mV]", value=self.maxSumVPerChannel[self.channelToPlot], inputWidth=60, validate="key", validatecommand=self.sanitizeDynamicInput)
        self.maxVInput.place(relx=0.030,rely=0.69)
        self.maxVButton = ctk.CTkButton(master = self.root,
                               text="Apply to all channels",
                               width=150,
                               height=25,
                               command=self.applySumVtoAll)
        self.maxVButton.place(relx=0.175,rely=0.69)

        self.histRangeLowIn = LabeledEntry(self.root, label="Hist. low lim. [mV]", value=self.histRange[0], inputWidth=50, validate="key", validatecommand=self.sanitizeDynamicInput)
        self.histRangeLowIn.place(relx=0.030,rely=0.75)
        self.histRangeHighIn = LabeledEntry(self.root, label="Hist. high lim. [mV]", value=self.histRange[1], inputWidth=50, validate="key", validatecommand=self.sanitizeDynamicInput)
        self.histRangeHighIn.place(relx=0.165,rely=0.75)


        self.channelExplanation = ctk.CTkLabel(master=self.root, text="Channel:",fg_color=['gray86', 'gray17'])
        self.channelExplanation.place(relx=0.080, rely=0.81)
        self.channelInput = ctk.CTkOptionMenu(master = self.root,
                               values=[str(i) for i in range(32)],
                               width=150,
                               height=25,
                               command=self.channelSelector)
        self.channelInput.place(relx=0.175,rely=0.81)

        self.plotExplanation = ctk.CTkLabel(master=self.root, text="Plot Mode:",fg_color=['gray86', 'gray17'])
        self.plotExplanation.place(relx=0.080, rely=0.87)
        self.plotSelect = ctk.CTkOptionMenu(master = self.root,
                               values=["MCA Histogram","Correlation Map","Trace Viewer"],
                               width=150,
                               height=25,
                               command=self.setMode)
        self.plotSelect.place(relx=0.175,rely=0.87)
        # # plotSelection (either 0, 1, or 2)
        # self.plotSelection = 2



        


        # Dialog to prevent you from closing it accidentally
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        # Let's a-go
        self.start = True
        self.autoUpdate()
        self.root.mainloop()

    def pickFile(self):
        self.listMode11Filename = ctk.filedialog.askopenfilename()
        self.sanitizeStaticInput()
        self.fileNameDisplay.configure(state="normal")
        self.fileNameDisplay.delete("0.0", "end")
        self.fileNameDisplay.insert("0.0", self.listMode11Filename)
        self.fileNameDisplay.configure(state="disabled")
        return 
    def updatePlot(self):
        self.sanitizeDynamicInput()
        if not self.dynamicValuesOK:
            return
        self.dynamicFrame.configure(fg_color='gray17')
        if not self.ready:
            return
        if self.existingData is None:
            return
        
        try:
            self.existingData, self.nextIndex, self.workingData, self.filtered = updatePlots(self.existingData, self.nextIndex, self.workingData, self.filtered, self.listMode11FileObject, self.headerSpacing, self.dtype, self.dtype2, self.ADCgain, self.pzPerChannel, self.shapingTime, self.gapTime, self.samplingRate, self.thresholdPerChannel, self.gradientPerChannel, self.histRange, self.gainPerChannel, self.maxSumVPerChannel, self.channelToPlot, self.plotSelection, self.root, debugLevel = 0)
        except Exception as e:
            print(f"Update plot error - {e}")

    def reInit(self):
        self.sanitizeStaticInput()
        if not self.staticValuesOK:
            return
        try:
            self.existingData, self.nextIndex, self.TRACELEN, self.headerSpacing, self.ADCgain, self.samplingRate, self.listMode11FileObject, self.dtype, self.dtype2, self.workingData, self.filtered = startupOrResetData(self.listMode11Filename)
            # print("TODO: put actual function here")
            self.ready = True
            self.staticFrame.configure(fg_color=['gray86', 'gray17'])
        except Exception as e:
            print(e)
            self.ready = False
        return

    def setMode(self,value):
        lookup = {"MCA Histogram":0,"Correlation Map":1,"Trace Viewer":2}
        self.plotSelection = lookup[value]
        print(self.plotSelection)
        return True
    # Call this function when dynamic input is modified to sanitize all dynamic inputs
    def sanitizeDynamicInput(self):
        if self.changingChannel:
            return True
        if not self.start:
            return True
        # self.staticExplanation.configure(fg_color='#e0e038')
        fail = False
        try:
            self.gradientPerChannel[self.channelToPlot] = float(self.gradInput.get()) # Not sign sensitive
            self.gainPerChannel[self.channelToPlot] = float(self.gainInput.get()) # Not sign sensitive
            if float(self.maxVInput.get()) < 0:
                print("fail sumV")
                fail = True
            if float(self.histRangeLowIn.get()) < 0:
                print("fail low")
                fail = True
            if float(self.histRangeHighIn.get()) < float(self.histRangeLowIn.get()):
                print("fail high")
                fail = True
        except Exception as e:
            print(f"dynamic check error - {e}")
            self.dynamicValuesOK = False
            self.dynamicFrame.configure(fg_color='#ff4040')
            return True
        if fail:
            self.dynamicFrame.configure(fg_color='#ff4040')
            self.dynamicValuesOK = False
            return True
        else:
            self.dynamicFrame.configure(fg_color='#e0e038')
    
        self.maxSumVPerChannel[self.channelToPlot] = float(self.maxVInput.get())
        self.histRange = [float(self.histRangeLowIn.get()),float(self.histRangeHighIn.get())]
        self.dynamicValuesOK = True

        return True

    def channelSelector(self, value):
        self.changedChannel = True
        self.sanitizeStaticInput()
        self.sanitizeDynamicInput()
        self.changingChannel = True
        
        value = int(value)
        self.channelToPlot = value
        self.pzInput.set(self.pzPerChannel[value])
        self.threshInput.set(self.thresholdPerChannel[value])
        self.gradInput.set(self.gradientPerChannel[value])
        self.gainInput.set(self.gainPerChannel[value])
        self.maxVInput.set(self.maxSumVPerChannel[value])
        
        self.changingChannel = False
        self.changedChannel = True
        self.sanitizeStaticInput()
        self.sanitizeDynamicInput()
        return True
    # Call this function when static input is modified to sanitize all static inputs
    def sanitizeStaticInput(self):
        if self.changingChannel:
            return True
        if not self.changedChannel:
            self.staticFrame.configure(fg_color='#e0e038')
        else:
            self.changedChannel = False
        if not self.start:
            return True
        # self.staticExplanation.configure(fg_color='#e0e038')
        fail = False
        try:
            if float(self.pzInput.get()) < 0:
                fail = True
            if float(self.shapingInput.get()) < 0:
                fail = True
            if float(self.gapInput.get()) < 0:
                fail = True
            if float(self.threshInput.get()) < 0:
                fail = True
        except Exception as e:
            self.staticValuesOK = False
            self.staticFrame.configure(fg_color='#ff4040')
            return True
        if fail:
            self.staticFrame.configure(fg_color='#ff4040')
            self.staticValuesOK = False
            return True
    
        self.pzPerChannel[self.channelToPlot] =  float(self.pzInput.get())
        self.shapingTime =  float(self.shapingInput.get())
        self.gapTime =  float(self.gapInput.get())
        self.thresholdPerChannel[self.channelToPlot] = float(self.threshInput.get())
        self.staticValuesOK = True

        # print(f"self.pzPerChannel = {self.pzPerChannel}")
        # print(f"self.shapingTime = {self.shapingTime}")
        # print(f"self.gapTime = {self.gapTime}")
        # print(f"self.thresholdPerChannel = {self.thresholdPerChannel}")
        
        return True
    def applyPZtoAll(self):
        self.sanitizeStaticInput()
        self.pzPerChannel = [float(self.pzInput.get()) for chan in range(32)]
        print(f"self.pzPerChannel = {self.pzPerChannel}")
    def applyThreshtoAll(self):
        self.sanitizeStaticInput()
        self.thresholdPerChannel = [float(self.threshInput.get()) for chan in range(32)]
        print(f"self.thresholdPerChannel = {self.thresholdPerChannel}")
    
    def applyGradtoAll(self):
        self.sanitizeDynamicInput()
        self.gradientPerChannel = [float(self.gradInput.get()) for chan in range(32)]
        print(f"self.gradientPerChannel = {self.gradientPerChannel}")
    def applyGaintoAll(self):
        self.sanitizeDynamicInput()
        self.gainPerChannel = [float(self.gainInput.get()) for chan in range(32)]
        print(f"self.gainPerChannel = {self.gainPerChannel}")
    def applySumVtoAll(self):
        self.sanitizeDynamicInput()
        self.maxSumVPerChannel = [float(self.maxVInput.get()) for chan in range(32)]
        print(f"self.maxSumVPerChannel = {self.maxSumVPerChannel}")
    
    
    def autoUpdate(self):
        if self.autoUpdateState.get():
            self.updatePlot()
        self.root.after(1000, self.autoUpdate)
            

    def on_closing(self):
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.root.destroy()
            sys.exit(0)

if __name__ == "__main__":        
    CTK_Window = ctkApp()


















































