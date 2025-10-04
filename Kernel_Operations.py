import threading
import time
import random
import queue
import matplotlib.pyplot as plt

# --- Global State and Queues ---
PROCESS_ID_COUNTER = 0
ready_queue = queue.Queue()  # Processes waiting for CPU
io_queue = queue.Queue()     # Processes waiting for I/O completion
cpu_log = []                 # Log for Visualization (Gantt Chart)

# --- 1. Process Control Block (PCB) ---
class Process:
    def __init__(self, required_cpu_time, required_io_time, num_io_bursts):
        global PROCESS_ID_COUNTER
        PROCESS_ID_COUNTER += 1
        self.pid = PROCESS_ID_COUNTER
        self.name = f"P-{self.pid}"
        self.state = "READY"
        self.cpu_time_left = required_cpu_time
        self.io_time_left = required_io_time
        self.io_bursts_remaining = num_io_bursts
        self.history = []
        self.lock = threading.Lock() # For synchronization
    
    def __repr__(self):
        return f"[{self.name} | {self.state}]"

# --- 2. The CPU Worker (The Scheduler in Action) ---
def cpu_worker(core_id, quantum=2):
    while True:
        try:
            # 1. FETCH from the Ready Queue (Scheduler Decision)
            process = ready_queue.get(timeout=1)
        except queue.Empty:
            # No processes in the ready queue, CPU is idle
            cpu_log.append((time.time(), f"Core {core_id}", "IDLE"))
            continue

        start_time = time.time()
        
        with process.lock:
            process.state = "RUNNING"
            
            # 2. Execute (Simulate running for a fixed quantum)
            burst_duration = min(quantum, process.cpu_time_left)
            time.sleep(burst_duration / 100) # Fast simulation
            process.cpu_time_left -= burst_duration

            # 3. Log the operation for the Gantt Chart
            cpu_log.append((start_time, f"Core {core_id}", process.name, burst_duration))

            # 4. Check for State Change (INTERRUPT/SYSTEM CALL)
            if process.cpu_time_left <= 0 and process.io_bursts_remaining == 0:
                # Task TERMINATED (Process finished all CPU/IO)
                process.state = "TERMINATED"
            elif process.io_bursts_remaining > 0 and random.random() < 0.5:
                # I/O INTERRUPT (Simulated System Call)
                process.state = "WAITING"
                process.io_bursts_remaining -= 1
                io_queue.put(process)
            elif process.cpu_time_left > 0:
                # TIME SLICE EXPIRED (Scheduler PREEMPTION)
                process.state = "READY"
                ready_queue.put(process)
        
        ready_queue.task_done()

# --- 3. The I/O Device Worker (Handling Asynchronous Tasks) ---
def io_device(device_name):
    while True:
        try:
            # 1. FETCH from the I/O Queue
            process = io_queue.get(timeout=1)
        except queue.Empty:
            continue
            
        io_start = time.time()
        with process.lock:
            # 2. Execute I/O (Simulate slow hardware operation)
            io_duration = process.io_time_left / (process.io_time_left * 10) # Using io_time_left as a factor
            time.sleep(io_duration)
            
            # 3. I/O Completion INTERRUPT (Signal back to the Kernel/CPU)
            process.state = "READY"
            ready_queue.put(process)
            
        io_queue.task_done()
        # Not strictly logged for CPU Gantt, but we could log it separately

# --- 4. The Bootloader/Init Process (Creating the initial workload) ---
def init_system(num_processes):
    for i in range(num_processes):
        p = Process(
            required_cpu_time=random.randint(5, 15),
            required_io_time=random.randint(1, 5),
            num_io_bursts=random.randint(1, 3)
        )
        p.state = "READY"
        ready_queue.put(p)
        print(f"System loaded {p}")

def visualize_kernel_operations(log):
    # Process the log to create a Gantt chart data structure
    fig, ax = plt.subplots(figsize=(15, 7))
    
    # Process and Core identification
    cores = sorted(list(set(item[1] for item in log)))
    core_map = {core: i for i, core in enumerate(cores)}
    
    # Assign colors to processes and special states
    process_names = sorted(list(set(item[2] for item in log if len(item) == 4)))
    colors = dict(zip(process_names, plt.cm.get_cmap('Set3', len(process_names)).colors))
    colors['IDLE'] = 'lightgray'

    # Create the Gantt chart bars
    for item in log:
        if len(item) == 4:
            start_time, core_name, proc_name, duration = item
            y_pos = core_map[core_name]
            
            color = colors.get(proc_name, 'black')
            ax.barh(y_pos, duration, left=start_time, height=0.8, color=color, edgecolor='black')
            ax.text(start_time + duration/2, y_pos, proc_name, ha='center', va='center', fontsize=8)
        
    # Final styling
    ax.set_yticks(range(len(cores)))
    ax.set_yticklabels(cores)
    ax.set_xlabel('Time')
    ax.set_ylabel('CPU Core')
    ax.set_title('Multi-Core Kernel Scheduling with Context Switching (Simulated)')
    ax.grid(axis='x', linestyle='--')
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # --- System Configuration ---
    NUM_CPU_CORES = 3
    NUM_IO_DEVICES = 1
    SIMULATION_DURATION = 15  # seconds
    
    print(f"Starting Kernel Simulation with {NUM_CPU_CORES} Cores...")

    # 1. Start I/O Devices
    io_threads = []
    for i in range(NUM_IO_DEVICES):
        t = threading.Thread(target=io_device, args=(f"DISK-{i}",), daemon=True)
        io_threads.append(t)
        t.start()
        
    # 2. Start CPU Workers (The Kernel Scheduler)
    cpu_threads = []
    for i in range(NUM_CPU_CORES):
        t = threading.Thread(target=cpu_worker, args=(i + 1,), daemon=True)
        cpu_threads.append(t)
        t.start()
    
    # 3. Load Initial Workload
    init_system(num_processes=8)
    
    # 4. Run the Simulation
    time.sleep(SIMULATION_DURATION)
    
    # 5. Stop (Threads will exit eventually due to daemon=True, but we force a stop for visualization)
    
    # 6. Final Visualization
    visualize_kernel_operations(cpu_log)
    print("\nSimulation Finished. Kernel logs visualized.")
