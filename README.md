# PDC Semester Projects
## Parallel & Distributed Computing

---

## Project 1 — Deadlock Detection
**File:** `deadlock_detection.py`

### Concept
Uses a **Resource Allocation Graph (RAG)** and **DFS-based cycle detection** to find deadlocked processes.

### How it works
1. Build a wait-for graph: P_i waits for P_j if P_i requests a resource that P_j holds
2. Run DFS — if a cycle is found → deadlock detected
3. GUI visualizes the graph with red highlighted cycle

### How to Run
```
python deadlock_detection.py
```

Tkinter is included with most standard Python installations on Windows. If it is missing, reinstall Python and make sure Tcl/Tk support is selected.

### Demo
Click **"Load Demo"** — loads 3 processes (P0, P1, P2) with a circular wait:
P0 → R1 → P1 → R2 → P2 → R0 → P0 (cycle = deadlock)

---

## Project 2 — Banker's Algorithm
**File:** `bankers_algorithm.py`

### Concept
Dijkstra's **Banker's Algorithm** for deadlock avoidance. Determines if the system is in a safe state.

### How it works
1. Input: Available resources, Max Need matrix, Allocation matrix
2. Calculate Need = Max - Allocation
3. Safety algorithm: simulate execution finding a safe sequence
4. Resource Request Simulator: check if a new request keeps system safe

### How to Run
```
python bankers_algorithm.py
```

### Demo
Click **"Load Demo (3P × 3R)"** — classic textbook example:
- 3 Processes, 3 Resource types
- Available: [3,3,2]
- Safe sequence found: P1 → P2 → P0

---

## Requirements
- Python 3.x
- Tkinter (built-in with standard Python installation)
- No external pip packages needed
