# Multi-Core Operating System Scheduler Simulation
This project is a high-fidelity, multi-threaded simulation of a core Operating System kernel component: the CPU Scheduler. It models preemptive Round Robin scheduling across multiple CPU cores, handling essential process lifecycle events including CPU bursts, I/O wait states, and context switching.

The simulation utilizes Python's threading and queue modules to accurately represent concurrency and resource queues. A detailed Gantt Chart visualization is produced upon completion to provide verifiable performance analysis of core utilization and process execution flow.

# Technical Architecture
The simulation is built upon three primary concurrent components and two key shared data structures:

Component	Type	Function
Process Class	Data Structure (PCB)	Stores the PCB data: PID, State (READY,RUNNING,WAITING), remaining CPU Time, and I/O Bursts. Uses a threading.Lock for atomic state transitions.
cpu_worker	Thread (CPU Core)	Implements the Round Robin scheduling logic. Fetches processes from the Ready Queue and handles preemption (time slice expiration) and I/O interrupts.
io_device	Thread (I/O Handler)	Simulates an asynchronous I/O hardware device. Fetches processes from the I/O Queue, applies a delay, and signals I/O Completion by returning the process to the Ready Queue.

Export to Sheets
# Execution and Configuration
Prerequisites
The simulation requires Python ≥3.6 and the Matplotlib library for visualization.

Bash

pip install matplotlib
System Configuration
System parameters are defined within the main execution block. These parameters allow for rigorous testing of load balancing and concurrency management.

Parameter	Location	Description	Default
NUM_CPU_CORES	Global	Number of concurrent CPU scheduler threads.	3
NUM_IO_DEVICES	Global	Number of concurrent I/O handler threads.	1
SIMULATION_DURATION	Global	The wall-clock time the simulation will run (in seconds).	15
quantum	cpu_worker args	The fixed time slice for the Round Robin algorithm.	2

Export to Sheets
Running the Simulation
Execute the Python script directly from the command line:

Bash

python scheduler_simulation.py
# Performance Analysis Output (Gantt Chart)
The visualize_kernel_operations function processes the chronological ‘cpu 
l
​
 og‘ to generate a Gantt Chart, which is essential for performance analysis.

Y-Axis: Represents the individual CPU Cores (e.g., Core 1, Core 2).

X-Axis: Represents the Simulated Time of execution.

Colored Blocks: Denotes the Process ID (P-1,P-2,…) running during that interval.

Light Gray: Indicates IDLE time for the respective core, highlighting scheduler inefficiency or low workload.

This chart provides a verifiable record of context switches and resource contention under the specified load.

(A technical screenshot of the Gantt chart would typically be inserted here.)

# Potential Enhancements
Metrics Calculation: Implement tracking for Turnaround Time, Waiting Time, and aggregate CPU Utilization.

Algorithm Swap: Integrate other scheduling policies (e.g., SJF,Priority Preemptive) with a configuration switch.

Overhead Modeling: Introduce explicit Context Switching Overhead (a small, fixed delay) to enhance realism.

Resource Management: Model other resources (e.g., mutexes, semaphores) and potential Deadlock Conditions.
