import matplotlib.pyplot as plt
import numpy as np
import time
from scipy.signal import fftconvolve
import math


#for 2d memory function
def convolution(stim, memoryFunc):
    #start timer
    tic = time.perf_counter()
    
    latency = []
    for i in range(len(stim)):
        #print("i=",i)
        summe=0
        for k in range(i):
            #
            #if latency[k]<0:
               # print("i-k=",stim[i]-stim[k])
                #print("latency[k]=", latency[k])
            m=memoryFunc(round(stim[i]-stim[k],4),latency[k])
            #print("m=",m)
            summe=summe+m
            if summe<0:
                print("summe "+str(summe))
                print(m)
                summe=0
        latency.append(summe)
    toc = time.perf_counter()
    #print(f"Simulation time: {(toc - tic):0.10f} s")
    return latency


def convolution_vec(stim, memoryFuncVec, iteration=0, typ="CMi"):
    """
    Stim is a 1D array (or list) of times.
    memoryFuncVec is a vectorized function returning an array of outputs 
    given arrays (x_arr, y_arr).
    """
    #start timer
    #tic = time.perf_counter()
    
    stim = np.asarray(stim, dtype=float)
    n = len(stim)
    latency = np.zeros(n, dtype=float)

    for i in range(n):
        # For each i, we do a "bulk" computation over k=0..i-1
        x_diff = stim[i] - stim[:i]     # shape (i,)
        lat_k  = latency[:i]           # shape (i,)
        
        vals = memoryFuncVec(x_diff, lat_k)  # shape (i,)
        latency[i] = np.sum(vals)

    #toc = time.perf_counter()
    #print(f"Simulation time: {(toc - tic)/60:0.10f} min")
    
    return latency

#with refractory period
def convolution_vec2(stim, memoryFuncVec, iteration=0, typ="CMi"):
    """
    stim: aufsteigend sortierte Stimuluszeiten in ms.
    NaN in latency bedeutet: Dieser Stimulus hat kein AP ausgelöst.
    """
    stim = np.asarray(stim, dtype=float)

    min_ap_interval_ms=0.019#in der ersten Iteration werden nur APs generiert, die mehr als 20ms auseinander liegen

    latency = np.full(len(stim), np.nan, dtype=float)
    last_ap_index = None
    
    if typ=="CMi":
        min_interval=0.019
    else:
        min_interval=0.001#1 ms


    for i in range(len(stim)): 
        # Nur mit dem letzten tatsächlich generierten AP vergleichen.
        if iteration==0 and last_ap_index is not None:#in der ersten Iteration werden nur APs generiert, die mehr als 20ms auseinander liegen, bei höheren Iterationen werden alle APs generiert
            interval = stim[i] - stim[last_ap_index]
            min_ap_interval_ms=max(latency[last_ap_index]*min_interval, min_interval)#pre-existing slowing
            #print(min_ap_interval_ms)
            if interval < min_ap_interval_ms:
                continue  # kein AP; last_ap_index bleibt unverändert

        # Nur generierte APs tragen zur Memory-Berechnung bei.
        previous_ap_indices = np.flatnonzero(~np.isnan(latency[:i]))
        x_diff = stim[i] - stim[previous_ap_indices]
        lat_k = latency[previous_ap_indices]

        latency[i] = np.sum(memoryFuncVec(x_diff, lat_k))
        last_ap_index = i

    return latency

#vectorized memory function for CMi
def memory_CMi_2(x_arr, y_arr):
    """
    Vectorized version of memory function.
    x_arr, y_arr are NumPy arrays of the same shape.
    Returns a NumPy array of the same shape with the elementwise result.
    """
    # constants
    a,b,c, d, e1, e2, f_, g, h, q = [
        0.22001242418622874, 0.001386879631280578, 0.0, 
        21.800065382804718, 0.10525234957525222, 0.0,
        7.530002307671147, 0.5531734919077812, 2.851578017360972,
        3.485490643651577
    ]

    # Prepare output array
    out = np.empty_like(x_arr, dtype=np.float64)

    # Masks for the piecewise conditions:
    mask_x_small  = (x_arr < 0.5)
    mask_y_large  = (y_arr > 0.5)
    mask1 = mask_x_small & mask_y_large         # x<0.5, y>0.5
    mask2 = mask_x_small & ~mask_y_large        # x<0.5, y<=0.5
    mask3 = ~mask_x_small                       # x>=0.5

    # 1) x < 0.5, y > 0.5
    out[mask1] = (
        np.exp(-d * (x_arr[mask1] - e1))
        - np.log(q * y_arr[mask1]) * h * np.exp(-f_ * (x_arr[mask1] - e2))
        + g
    )
    
    # 2) x < 0.5, y <= 0.5
    out[mask2] = (
        np.exp(-d * (x_arr[mask2] - e1))
        - np.log(q * 0.5) * h * np.exp(-f_ * (x_arr[mask2] - e2))
        + g
    )
    
    # 3) x >= 0.5
    #    res = a - b*x - c*y, but clipped to 0 if negative
    tmp = a - b * x_arr[mask3] - c * y_arr[mask3]
    tmp[tmp < 0] = 0
    out[mask3] = tmp

    return out

#smoother Übergang zwischen den beiden Teilen der Funktion
def memory_CMi(x_arr, y_arr):
    x_arr = np.asarray(x_arr)
    y_arr = np.asarray(y_arr)

    if x_arr.shape != y_arr.shape:
        raise ValueError("x_arr und y_arr müssen dieselbe Form haben.")

    a, b, c, d, e1, e2, f_, g, h, q = [
        0.22001242418622874, 0.001386879631280578, 0.0,
        21.800065382804718, 0.10525234957525222, 0.0,
        7.530002307671147, 0.5531734919077812, 2.851578017360972,
        3.485490643651577
    ]

    x_start = 0.40
    x_end = 0.50

    out = np.empty_like(x_arr, dtype=np.float64)

    def left_branch(x, y):
        # Entspricht den bisherigen Fällen y > 0.5 und y <= 0.5
        return (
            np.exp(-d * (x - e1))
            - np.log(q * np.maximum(y, 0.5))
              * h * np.exp(-f_ * (x - e2))
            + g
        )

    def right_branch(x, y):
        return np.maximum(a - b * x - c * y, 0.0)

    left = x_arr <= x_start
    right = x_arr >= x_end
    middle = ~(left | right)

    out[left] = left_branch(x_arr[left], y_arr[left])
    out[right] = right_branch(x_arr[right], y_arr[right])

    x = x_arr[middle]
    y = y_arr[middle]

    # t läuft im Übergangsintervall von 0 bis 1.
    t = (x - x_start) / (x_end - x_start)

    # Quintic Smoothstep: an beiden Enden sind die erste und
    # zweite Ableitung der Gewichtung gleich null.
    weight = t**3 * (10 - 15*t + 6*t**2)

    out[middle] = (
        (1 - weight) * left_branch(x, y)
        + weight * right_branch(x, y)
    )
    
    return out


#x: isi
#y: pre-existing slowing
def memory_CM_2(x_arr, y_arr):#Yazhini
    """
    Vectorized version of memory function.
    x_arr, y_arr are NumPy arrays of the same shape.
    Returns a NumPy array of the same shape with the elementwise result.
    """

    # constants
    a,b,c, d, e1, e2, f_, g, h, q = [
        0.13641201102376302, 0.005609318714023002, 0.07467626884305203, 
        np.float64(412.7067507003495), np.float64(0.010201042603043773), np.float64(0.03908258513484546), 
        np.float64(10.433666423237094), np.float64(0.9058171701366691), np.float64(2.6371717916213333), np.float64(0.5510621180706812)
    ]

    # Prepare output array: x <= 0.0053 stays zero
    out = np.zeros_like(x_arr, dtype=np.float64)

    # Masks for values that need calculation
    mask_active = x_arr > 0.0053# entrainment interval

    # Masks for the piecewise conditions:
    mask_x_small = mask_active & (x_arr < 0.5)
    mask_y_large  = (y_arr > 0.5)
    mask1 = mask_x_small & mask_y_large         # x<0.5, y>0.5
    mask2 = mask_x_small & ~mask_y_large        # x<0.5, y<=0.5
    mask3 = ~mask_x_small                       # x>=0.5

    # 1) x < 0.5, y > 0.5
    out[mask1] = (
        np.exp(-d * (x_arr[mask1] - e1))
        - np.log(q * y_arr[mask1]) * h * np.exp(-f_ * (x_arr[mask1] - e2))
        + g
    )
    
    # 2) x < 0.5, y <= 0.5
    out[mask2] = (
        np.exp(-d * (x_arr[mask2] - e1))
        - np.log(q * 0.5) * h * np.exp(-f_ * (x_arr[mask2] - e2))
        + g
    )
    
    # 3) x >= 0.5
    #    res = a - b*x - c*y, but clipped to 0 if negative
    y_nonnegative = np.maximum(y_arr[mask3], 0)
    tmp = a - b * x_arr[mask3] + c * np.log1p(y_nonnegative)
    tmp[tmp < 0] = 0
    out[mask3] = tmp

    return out

def memory_CM_3(x_arr, y_arr):#linear part from Yazhini and non-linear part from CMi
    """
    Vectorized version of memory function.
    x_arr, y_arr are NumPy arrays of the same shape.
    Returns a NumPy array of the same shape with the elementwise result.
    """

    # constants
    a,b,c, d, e1, e2, f_, g, h, q = [
        0.13641201102376302, 0.005609318714023002, 0.07467626884305203, 
        21.800065382804718, 0.10525234957525222, 0.0,
        7.530002307671147, 0.5531734919077812, 2.851578017360972,
        3.485490643651577
    ]

    # Prepare output array: x <= 0.0053 stays zero
    out = np.zeros_like(x_arr, dtype=np.float64)

    # Masks for values that need calculation
    mask_active = x_arr > 0.0053# entrainment interval

    # Masks for the piecewise conditions:
    #mask_x_small = mask_active & (x_arr < 0.5)# entrainment interval
    mask_x_small  = (x_arr < 0.5)
    mask_y_large  = (y_arr > 0.5)
    mask1 = mask_x_small & mask_y_large         # x<0.5, y>0.5
    mask2 = mask_x_small & ~mask_y_large        # x<0.5, y<=0.5
    mask3 = ~mask_x_small                       # x>=0.5

    # 1) x < 0.5, y > 0.5
    out[mask1] = (
        np.exp(-d * (x_arr[mask1] - e1))
        - np.log(q * y_arr[mask1]) * h * np.exp(-f_ * (x_arr[mask1] - e2))
        + g
    )
    
    # 2) x < 0.5, y <= 0.5
    out[mask2] = (
        np.exp(-d * (x_arr[mask2] - e1))
        - np.log(q * 0.5) * h * np.exp(-f_ * (x_arr[mask2] - e2))
        + g
    )
    
    # 3) x >= 0.5
    #    res = a - b*x - c*y, but clipped to 0 if negative
    y_nonnegative = np.maximum(y_arr[mask3], 0)
    tmp = a - b * x_arr[mask3] + c * np.log1p(y_nonnegative)
    tmp[tmp < 0] = 0
    out[mask3] = tmp

    return out

import numpy as np

def memory_CM(x_arr, y_arr):
    """
    Vektorisierte Memory-Funktion mit glattem Übergang zwischen
    dem nichtlinearen und dem linearen Funktionsteil.
    """
    x_arr = np.asarray(x_arr)
    y_arr = np.asarray(y_arr)

    x_start = 0.40
    x_end = 0.50

    if x_arr.shape != y_arr.shape:
        raise ValueError("x_arr und y_arr müssen dieselbe Form haben.")

    a, b, c, d, e1, e2, f_, g, h, q = [
        0.13641201102376302, 0.005609318714023002,
        0.07467626884305203, 21.800065382804718,
        0.10525234957525222, 0.0,
        7.530002307671147, 0.5531734919077812,
        2.851578017360972, 3.485490643651577
    ]

    def nonlinear_part(x, y):
        return (
            np.exp(-d * (x - e1))
            - np.log(q * np.maximum(y, 0.5))
              * h * np.exp(-f_ * (x - e2))
            + g
        )

    def linear_part(x, y):
        y_nonnegative = np.maximum(y, 0)
        return np.maximum(
            a - b * x + c * np.log1p(y_nonnegative),
            0
        )

    out = np.empty_like(x_arr, dtype=np.float64)

    left = x_arr <= x_start
    right = x_arr >= x_end
    middle = ~(left | right)

    out[left] = nonlinear_part(x_arr[left], y_arr[left])
    out[right] = linear_part(x_arr[right], y_arr[right])

    x = x_arr[middle]
    y = y_arr[middle]
    t = (x - x_start) / (x_end - x_start)

    # Gewicht von 0 nach 1, mit verschwindender erster und
    # zweiter Ableitung an beiden Intervallgrenzen
    weight = t**3 * (10 - 15*t + 6*t**2)

    out[middle] = (
        (1 - weight) * nonlinear_part(x, y)
        + weight * linear_part(x, y)
    )

    return out

#stim: stimulation protocol
#num_datasets: number of iterations
def convolution_iteration_(stim, num_datasets=10, typ="CMi"):

    stim_new=stim
    stim_original=stim
    totalLatency=0
    allLatencies=[]
    allStims=[]
    for i in range(num_datasets):
        allStims.append(stim_new)
        if typ=="CMi":
            relLatency=convolution_vec(stim_new, memory_CMi, i, typ)#calculate latency in %
        else:
            relLatency=convolution_vec(stim_new, memory_CM, i, typ)#calculate latency in %
        relLatency = np.array(relLatency)
        startingLatency=0.5 #in s
        latency_shift=(startingLatency*relLatency/100) #in s; how much the latency is shifted
        stim_new=[sum(x) for x in zip(stim_new, latency_shift)]# add the latency shift to the stim times to get the new stim times
        stim_new = np.array(stim_new)

        # ensure minimal ISI of 5.3ms (Weidner, entrainment interval)
        minISI=0.0053
        for j in range(len(stim_new)-1):
            if stim_new[j+1]-minISI <= stim_new[j]:
                #shift to maintain order
                stim_new[j+1]=stim_new[j]+minISI
        
        if i==0:
            totalLatency=relLatency
        else:
            totalLatency=totalLatency+relLatency
        
        total=totalLatency/(i+1)
        allLatencies.append(total)
        
    return allLatencies, allStims
  
#stim: vector with stimulation times
#num_iterations: number of iterations
#ds: stepsize in space (in cm) 
#typ: fiber type (CM or CMi)
#startingLatency: latency that the fiber has in the beginning (in s)
def convolution_iteration(stim, num_iterations=10, ds=1, typ="CMi", startingLatency=0.5):

    stim_new=stim
    stim_original=stim
    totalLatency=0
    allLatencies=[]
    allStims=[]
    ds=ds/10# since model was optimized for data that was ca. 10 cm apart
    for i in range(num_iterations):
        allStims.append(stim_new)
        if typ=="CMi":
            relLatency=convolution_vec(stim_new, memory_CMi, i, typ)#calculate latency in %
        else:
            relLatency=convolution_vec(stim_new, memory_CM, i, typ)#calculate latency in %
        relLatency = np.array(relLatency)
        relLatency=relLatency
        startingLatency=0.5*ds #in s
        latency_shift=(startingLatency*relLatency/100) #in s; how much the latency is shifted
        stim_new=[sum(x) for x in zip(stim_new, latency_shift)]# add the latency shift to the stim times to get the new stim times
        stim_new = np.array(stim_new)

        # ensure minimal ISI of 5.3ms (Weidner, entrainment interval)
        minISI=0.0053
        for j in range(len(stim_new)-1):
            if stim_new[j+1]-minISI <= stim_new[j]:
                #shift to maintain order
                stim_new[j+1]=stim_new[j]+minISI
        
        if i==0:
            totalLatency=relLatency
        else:
            totalLatency=totalLatency+relLatency
        
        total=totalLatency/(i+1)
        allLatencies.append(total)
        
    return allLatencies, allStims        
    

















    