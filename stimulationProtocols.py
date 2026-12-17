#numberPrevPulses: number of previous pulses before protocol starts
#backFreq: isi of background pulses
#numReg: number of regular pulses in between extra pulses
#nExtra: number of extra pulses
def setStimRecoveryCycle(numberPrevPulses=100, backFreq=1, numReg=30, nExtra=1):
    vec=[]
    offset=0
    for i in range(1,numberPrevPulses+1):
        vec.append(offset+i*backFreq)
    lastPulse=offset+numberPrevPulses*backFreq
    #extras=[1, 0.5, 0.25, 0.15, 0.1, 0.05, 0.04, 0.03, 0.02]#distance to next regular puls
    #extras=[0.15, 0.1, 0.05, 0.04, 0.03, 0.02]#distance to next regular puls
    extras=[0.02, 0.03, 0.04, 0.05, 0.1, 0.15, 0.25, 0.5, 1]#distance to next regular puls
    for e in extras:
        vec.append(lastPulse+backFreq)
        #extra pulse
        for n in range(nExtra):
            #vec.append(lastPulse+backFreq-(nExtra-n)*e)
            vec.append(lastPulse+backFreq+(n+1)*e)
        lastPulse=vec[-1]
        #regular pulses
        for i in range(1,numReg+1):
            vec.append(lastPulse+i*backFreq)
        lastPulse=vec[-1]
    return vec

#numberPrevPulses: number of previous pulses before protocol starts
#backFreq: isi of background pulses
#numReg: number of regular pulses in between extra pulses
#nExtra: number of extra pulses
def setStimRecoveryCycle_old(numberPrevPulses=100, backFreq=1, numReg=30, nExtra=1):
    vec=[]
    offset=0
    for i in range(1,numberPrevPulses+1):
        vec.append(offset+i*backFreq)
    lastPulse=offset+numberPrevPulses*backFreq
    #extras=[1, 0.5, 0.25, 0.15, 0.1, 0.05, 0.04, 0.03, 0.02]#distance to next regular puls
    #extras=[0.15, 0.1, 0.05, 0.04, 0.03, 0.02]#distance to next regular puls
    extras=[0.02, 0.03, 0.04, 0.05, 0.1, 0.15, 0.25, 0.5, 1]#distance to next regular puls
    for e in extras:
        if backFreq-(nExtra)*e > 0:
            #extra pulse
            for n in range(nExtra):
                vec.append(lastPulse+backFreq-(nExtra-n)*e)
            #regular pulses
            for i in range(1,numReg+1):
                vec.append(lastPulse+i*backFreq)
            lastPulse=lastPulse+numReg*backFreq
    return vec

def setStimulationProtocol(prot, previousStim=False):
    i=0
    vec = []
    if prot==11:#elID with recovery
        #20 pulses at 0.125 Hz -> one pulse every 8 seconds
        for i in range(1,21):
            vec.append(i*8)
        lastPulse=20*8
        #20 pulses at 0.25 Hz -> one pulse every 4 seconds
        for i in range(1,21):
            vec.append(lastPulse+i*4)
        lastPulse=lastPulse+20*4
        #30 pulses at 0.5 Hz -> one pulse every 2 seconds
        for i in range(1,31):
            vec.append(lastPulse+i*2)
        lastPulse=lastPulse+30*2
        #10 pulses at 0.25 Hz -> one pulse every 4 seconds
        for i in range(1,16):
            vec.append(lastPulse+i*4)

    elif prot==15:#2 Hz, 3min
        #30 pulses at 2 Hz -> two pulses every second
        offset=0
        for i in range(1,361):
            vec.append(offset+i*0.5)
        lastPulse=360*0.5
        #recovery: 10 pulses at 1/4 Hz -> one pulse every 4 seconds
        for i in range(1,11):
            vec.append(lastPulse+i*4)
    elif prot=="DP":#old Doppelpuls
        #20 pulses at 0.25 Hz -> one pulse every 4 seconds
        #to stabilize latency
        offset=0
        numberPrevPulses=100
        for i in range(1,numberPrevPulses+1):
            vec.append(offset+i*4)
        lastPulse=offset+numberPrevPulses*4
        extras=[2, 1, 0.5, 0.25, 0.15, 0.1, 0.05, 0.04, 0.03, 0.02]#distance to next regular puls
        numReg=30#number of regular pulses
        for e in extras:
            #one extra pulse
            vec.append(lastPulse+4-e)
            #regular pulses
            for i in range(1,numReg+1):
                vec.append(lastPulse+i*4)
            lastPulse=lastPulse+numReg*4
    elif prot=="DP_1Hz_Serra":#old Doppelpuls
        #100 pulses at 1 Hz 
        #to stabilize latency
        offset=0
        numberPrevPulses=100
        baseFreq=1
        for i in range(1,numberPrevPulses+1):
            vec.append(offset+i*baseFreq)
        lastPulse=offset+numberPrevPulses*baseFreq
        extras=[334.1/1000, 200.8/1000, 100.4/1000, 50.6/1000, 17.6/1000, 10.7/1000, 8.4/1000]#distance to next regular puls in s
        numReg=30#number of regular pulses
        for e in extras:
            #one extra pulse
            vec.append(lastPulse+baseFreq-e)
            #regular pulses
            for i in range(1,numReg+1):
                vec.append(lastPulse+i*baseFreq)
            lastPulse=lastPulse+numReg*baseFreq
    elif prot=="DPNew":#neues Doppelpulsprotokoll, Weidner, 50ms
        numberOfPulses=20
        for i in range(1,numberOfPulses+1):
            vec.append(i*16)
            vec.append(i*16+0.05)
        lastPulse=numberOfPulses*16+0.05
        numberOfPulses=30
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*8)
            vec.append(lastPulse+i*8+0.05)
        lastPulse+=numberOfPulses*8+0.05
        numberOfPulses=30
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*6)
            vec.append(lastPulse+i*6+0.05)
        lastPulse+=numberOfPulses*6+0.05
        numberOfPulses=40
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*4)
            vec.append(lastPulse+i*4+0.05)
        lastPulse+=numberOfPulses*4+0.05
        numberOfPulses=80
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*2)
            vec.append(lastPulse+i*2+0.05)
        lastPulse+=numberOfPulses*2+0.05
        numberOfPulses=100
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*1.5)
            vec.append(lastPulse+i*1.5+0.05)
        lastPulse+=numberOfPulses*1.5+0.05
        numberOfPulses=150
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*1)
            vec.append(lastPulse+i*1+0.05)
        lastPulse+=numberOfPulses*1+0.05
        '''
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*0.75)
            vec.append(lastPulse+i*0.75+0.05)
        lastPulse+=numberOfPulses*0.75+0.05
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*2/3)
            vec.append(lastPulse+i*2/3+0.05)
        lastPulse+=numberOfPulses*2/3+0.05
        '''
    elif prot=="DPNew2":#neues Doppelpulsprotokoll, Weidner, distance 20ms
        numberOfPulses=20
        for i in range(1,numberOfPulses+1):
            vec.append(i*16)
            vec.append(i*16+0.02)
        lastPulse=numberOfPulses*16
        print(lastPulse)
        numberOfPulses=30
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*8)
            vec.append(lastPulse+i*8+0.02)
        lastPulse+=numberOfPulses*8
        print(lastPulse)
        numberOfPulses=30
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*6)
            vec.append(lastPulse+i*6+0.02)
        lastPulse+=numberOfPulses*6
        print(lastPulse)
        numberOfPulses=40
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*4)
            vec.append(lastPulse+i*4+0.02)
        lastPulse+=numberOfPulses*4
        print(lastPulse)
        numberOfPulses=80
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*2)
            vec.append(lastPulse+i*2+0.02)
        lastPulse+=numberOfPulses*2
        print(lastPulse)
        numberOfPulses=100
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*1.5)
            vec.append(lastPulse+i*1.5+0.02)
        lastPulse+=numberOfPulses*1.5
        print(lastPulse)
        numberOfPulses=150
        for i in range(1,numberOfPulses+1):
            vec.append(lastPulse+i*1)
            vec.append(lastPulse+i*1+0.02)
        lastPulse+=numberOfPulses*1
        print(lastPulse)
    
    elif prot=="FF_5Hz":#following frequency - 5Hz
        offset=0
        numberOfPulses=25
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*0.2)

    elif prot=="FF_10Hz":#following frequency - 10Hz
        offset=0
        numberOfPulses=25
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*0.1)

    elif prot=="FF_20Hz":#following frequency - 20Hz
        offset=0
        numberOfPulses=25
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*0.05)

    elif prot=="FF_50Hz":#following frequency - 50Hz
        numberOfPulses=4
        numberOfBursts=6
        lastPulse=0
        for j in range(1, numberOfBursts+1):
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+i*0.02)
            lastPulse=lastPulse+numberOfPulses*0.02+0.18
            
    elif prot=="FF_100Hz":#following frequency - 100Hz
        numberOfPulses=4
        numberOfBursts=6
        lastPulse=0
        for j in range(1, numberOfBursts+1):
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+i*0.01)
            lastPulse=lastPulse+numberOfPulses*0.01+0.19
            
        
    elif prot=="FF_5Hz_ADS":#following frequency - indirect
        offset=0
        #20 pulses, 1/4Hz
        numberOfPulses=20
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*4)
        lastPulse=offset+numberOfPulses*4
        
        nP=[2,4,8]
        for j in range(3):
            #2,4 or 6 pulses, 5Hz
            numberOfPulses=nP[j]
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+2-(numberOfPulses-i)*0.2)

            #10 pulses, 1/4Hz
            numberOfPulses=10
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+i*4)
            lastPulse=lastPulse+numberOfPulses*4
        
    elif prot=="FF_10Hz_ADS":#following frequency - indirect
        offset=0
        #20 pulses, 1/4Hz
        numberOfPulses=20
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*4)
        lastPulse=offset+numberOfPulses*4
        
        nP=[2,4,8]
        for j in range(3):
            #2,4 or 6 pulses, 5Hz
            numberOfPulses=nP[j]
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+2-(numberOfPulses-i)*0.1)

            #10 pulses, 1/4Hz
            numberOfPulses=10
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+i*4)
            lastPulse=lastPulse+numberOfPulses*4

        
    elif prot=="FF_20Hz_ADS":#following frequency - indirect
        offset=0
        #20 pulses, 1/4Hz
        numberOfPulses=20
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*4)
        lastPulse=offset+numberOfPulses*4
        
        nP=[2,4,8]
        for j in range(3):
            #2,4 or 6 pulses, 5Hz
            numberOfPulses=nP[j]
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+2-(numberOfPulses-i)*0.05)

            #10 pulses, 1/4Hz
            numberOfPulses=10
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+i*4)
            lastPulse=lastPulse+numberOfPulses*4
        
    elif prot=="FF_50Hz_ADS":#following frequency - indirect
        offset=0
        #20 pulses, 1/4Hz
        numberOfPulses=20
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*4)
        lastPulse=offset+numberOfPulses*4
        
        nP=[2,4,8]
        for j in range(3):
            #2,4 or 6 pulses, 5Hz
            numberOfPulses=nP[j]
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+2-(numberOfPulses-i)*0.02)

            #10 pulses, 1/4Hz
            numberOfPulses=10
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+i*4)
            lastPulse=lastPulse+numberOfPulses*4
        
    elif prot=="FF_100Hz_ADS":#following frequency - indirect
        offset=0
        #20 pulses, 1/4Hz
        numberOfPulses=20
        for i in range(1,numberOfPulses+1):
            vec.append(offset+i*4)
        lastPulse=offset+numberOfPulses*4
        
        nP=[2,4,8]
        for j in range(3):
            #2,4 or 6 pulses, 5Hz
            numberOfPulses=nP[j]
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+2-(numberOfPulses-i)*0.01)

            #10 pulses, 1/4Hz
            numberOfPulses=10
            for i in range(1,numberOfPulses+1):
                vec.append(lastPulse+i*4)
            lastPulse=lastPulse+numberOfPulses*4

    return vec

        
        
        