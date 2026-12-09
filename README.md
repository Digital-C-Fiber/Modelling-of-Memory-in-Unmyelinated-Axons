# Modelling-of-Memory-in-Unmyelinated-Axons
An efficient model to predict conduction velocity changes in unmyelinated axons, based on "memory" where prior activity modulates subsequent action potential speeds. Incorporating linear long-term and non-linear short-term memory components, it predicts propagation speeds using a memory function.

## Requirements:
- Python

## Installation and Usage:
- download the files
- examples how to use the 1D and 2D model are given in the corresponding Notebook files
- convolution_1D.py and convolution_2D.py contain the respective definitions of the memory functions and the function that convolves the memory function with a given signal/stimulation protocol
- stimulationProtocols.py defines examplary signals for the convolution
- plot.py contains some functions to plot the resulting latencies of the pre-defined stimulation protocols

## Citation:
How to cite

If you refer to the model or its underlying method, please cite the associated paper:

DOI: 10.1113/JP290729

If you use this software in your research, please also cite the specific software release you used. Each release has its own DOI in the Zenodo archive (https://zenodo.org/records/17182121). Please use the DOI for the version you used. If you need to cite the software generally rather than a particular release, you can use the archive’s concept DOI, which represents all versions.

Citation metadata is also provided in CITATION.cff.
