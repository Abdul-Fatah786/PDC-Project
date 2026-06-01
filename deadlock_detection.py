import tkinter as tk
from tkinter import ttk, messagebox
import math

# ─────────────────────────────────────────────
#  DEADLOCK DETECTION  –  Resource Allocation Graph
#  PDC Semester Project  |  Cycle Detection via DFS
# ─────────────────────────────────────────────

class DeadlockDetector:
    def __init__(self):
        self.processes = []
        self.resources = []
        # allocation[p][r] = units held
        self.allocation = {}
        # request[p][r]    = units waiting for
        self.request = {}

    def add_process(self, p):
        if p not in self.processes:
            self.processes.append(p)
            self.allocation[p] = {r: 0 for r in self.resources}
            self.request[p]    = {r: 0 for r in self.resources}

    def add_resource(self, r):
        if r not in self.resources:
            self.resources.append(r)
            for p in self.processes:
                self.allocation[p][r] = 0
                self.request[p][r]    = 0

    def set_allocation(self, p, r, val):
        if p not in self.processes:
            raise ValueError(f"Unknown process: {p}")
        if r not in self.resources:
            raise ValueError(f"Unknown resource: {r}")
        self.allocation[p][r] = val

    def set_request(self, p, r, val):
        if p not in self.processes:
            raise ValueError(f"Unknown process: {p}")
        if r not in self.resources:
            raise ValueError(f"Unknown resource: {r}")
        self.request[p][r] = val

    def detect(self):
        """
        Build a wait-for graph and run DFS cycle detection.
        P_i waits for P_j if P_i requests a resource that P_j holds.
        Returns (deadlocked_processes, cycle_edges)
        """
        # Build wait-for graph
        wait_for = {p: set() for p in self.processes}
        for pi in self.processes:
            for r in self.resources:
                if self.request[pi][r] > 0:
                    for pj in self.processes:
                        if pj != pi and self.allocation[pj][r] > 0:
                            wait_for[pi].add(pj)

        # DFS cycle detection
        visited  = set()
        rec_stack = set()
        cycle_nodes = set()
        cycle_edges = set()

        def dfs(node, path):
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            for neighbour in wait_for[node]:
                if neighbour not in visited:
                    if dfs(neighbour, path):
                        return True
                elif neighbour in rec_stack:
                    # Found cycle – collect it
                    idx = path.index(neighbour)
                    cycle = path[idx:]
                    for n in cycle:
                        cycle_nodes.add(n)
                    for i in range(len(cycle)):
                        cycle_edges.add((cycle[i], cycle[(i+1) % len(cycle)]))
                    return True
            path.pop()
            rec_stack.discard(node)
            return False

        for p in self.processes:
            if p not in visited:
                dfs(p, [])

        return cycle_nodes, cycle_edges, wait_for


# ─────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Deadlock Detection – Resource Allocation Graph")
        self.configure(bg="#0f1117")
        self.resizable(True, True)

        self.detector = DeadlockDetector()
        self._build_ui()

    # ── UI Layout ──────────────────────────────
    def _build_ui(self):
        # Title bar
        title = tk.Label(self, text="⚙  DEADLOCK DETECTION", font=("Courier", 16, "bold"),
                         bg="#0f1117", fg="#00e5ff")
        title.pack(pady=(14, 0))
        sub = tk.Label(self, text="Resource Allocation Graph  |  Cycle Detection via DFS",
                       font=("Courier", 9), bg="#0f1117", fg="#546e7a")
        sub.pack()

        main = tk.Frame(self, bg="#0f1117")
        main.pack(fill="both", expand=True, padx=14, pady=10)

        # ── Left panel ──
        left = tk.Frame(main, bg="#161b22", bd=0, relief="flat")
        left.pack(side="left", fill="y", padx=(0, 8), ipadx=10, ipady=10)

        self._section(left, "ADD NODES")

        rf = tk.Frame(left, bg="#161b22")
        rf.pack(pady=4)
        tk.Label(rf, text="Process:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=0,sticky="w")
        self.proc_entry = self._entry(rf); self.proc_entry.grid(row=0,column=1,padx=4)
        self._btn(rf, "Add", self._add_process).grid(row=0,column=2)

        rf2 = tk.Frame(left, bg="#161b22")
        rf2.pack(pady=4)
        tk.Label(rf2, text="Resource:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=0,sticky="w")
        self.res_entry = self._entry(rf2); self.res_entry.grid(row=0,column=1,padx=4)
        self._btn(rf2, "Add", self._add_resource).grid(row=0,column=2)

        self._section(left, "ALLOCATION  (process holds resource)")
        af = tk.Frame(left, bg="#161b22"); af.pack(pady=4)
        tk.Label(af, text="P:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=0)
        self.alloc_p = self._entry(af, w=6); self.alloc_p.grid(row=0,column=1,padx=2)
        tk.Label(af, text="R:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=2)
        self.alloc_r = self._entry(af, w=6); self.alloc_r.grid(row=0,column=3,padx=2)
        tk.Label(af, text="Units:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=4)
        self.alloc_v = self._entry(af, w=4); self.alloc_v.grid(row=0,column=5,padx=2)
        self._btn(af, "Set", self._set_allocation).grid(row=0,column=6)

        self._section(left, "REQUEST  (process waits for resource)")
        qf = tk.Frame(left, bg="#161b22"); qf.pack(pady=4)
        tk.Label(qf, text="P:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=0)
        self.req_p = self._entry(qf, w=6); self.req_p.grid(row=0,column=1,padx=2)
        tk.Label(qf, text="R:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=2)
        self.req_r = self._entry(qf, w=6); self.req_r.grid(row=0,column=3,padx=2)
        tk.Label(qf, text="Units:", bg="#161b22", fg="#cfd8dc", font=("Courier",9)).grid(row=0,column=4)
        self.req_v = self._entry(qf, w=4); self.req_v.grid(row=0,column=5,padx=2)
        self._btn(qf, "Set", self._set_request).grid(row=0,column=6)

        tk.Frame(left, bg="#263238", height=1).pack(fill="x", pady=10)

        btn_row = tk.Frame(left, bg="#161b22"); btn_row.pack()
        self._btn(btn_row, "▶  DETECT", self._detect, accent=True).pack(side="left", padx=4)
        self._btn(btn_row, "Load Demo", self._load_demo).pack(side="left", padx=4)
        self._btn(btn_row, "Reset", self._reset).pack(side="left", padx=4)

        self.status = tk.Label(left, text="", font=("Courier", 10, "bold"),
                               bg="#161b22", fg="#00e5ff", wraplength=260, justify="center")
        self.status.pack(pady=8)

        # ── Right panel – canvas ──
        right = tk.Frame(main, bg="#0d1117")
        right.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(right, bg="#0d1117", highlightthickness=0, width=540, height=480)
        self.canvas.pack(fill="both", expand=True)

        self._draw_placeholder()

    # ── Helpers ────────────────────────────────
    def _section(self, parent, text):
        tk.Label(parent, text=f"── {text} ──", font=("Courier", 8, "bold"),
                 bg="#161b22", fg="#37474f").pack(pady=(10,2))

    def _entry(self, parent, w=8):
        e = tk.Entry(parent, width=w, bg="#1e2730", fg="#e0e0e0",
                     insertbackground="white", relief="flat",
                     font=("Courier", 9), bd=4)
        return e

    def _btn(self, parent, text, cmd, accent=False):
        bg = "#00bcd4" if accent else "#1e3a4a"
        fg = "#0d1117" if accent else "#90caf9"
        return tk.Button(parent, text=text, command=cmd,
                         bg=bg, fg=fg, activebackground="#4dd0e1",
                         font=("Courier", 9, "bold"), relief="flat",
                         padx=8, pady=4, cursor="hand2")

    # ── Data operations ─────────────────────────
    def _add_process(self):
        p = self.proc_entry.get().strip()
        if p:
            self.detector.add_process(p)
            self.proc_entry.delete(0, "end")
            self._refresh_graph()

    def _add_resource(self):
        r = self.res_entry.get().strip()
        if r:
            self.detector.add_resource(r)
            self.res_entry.delete(0, "end")
            self._refresh_graph()

    def _set_allocation(self):
        try:
            p,r,v = self.alloc_p.get().strip(), self.alloc_r.get().strip(), int(self.alloc_v.get())
            self.detector.set_allocation(p,r,v)
            self._refresh_graph()
        except: messagebox.showerror("Error","Check inputs")

    def _set_request(self):
        try:
            p,r,v = self.req_p.get().strip(), self.req_r.get().strip(), int(self.req_v.get())
            self.detector.set_request(p,r,v)
            self._refresh_graph()
        except: messagebox.showerror("Error","Check inputs")

    def _load_demo(self):
        self._reset()
        d = self.detector
        for x in ["P0","P1","P2"]: d.add_process(x)
        for x in ["R0","R1","R2"]: d.add_resource(x)
        # Allocation
        d.set_allocation("P0","R0",1)
        d.set_allocation("P1","R1",1)
        d.set_allocation("P2","R2",1)
        # Requests forming a cycle: P0→R1, P1→R2, P2→R0
        d.set_request("P0","R1",1)
        d.set_request("P1","R2",1)
        d.set_request("P2","R0",1)
        self._detect()

    def _reset(self):
        self.detector = DeadlockDetector()
        self.status.config(text="", fg="#00e5ff")
        self._draw_placeholder()

    # ── Detection + graph ───────────────────────
    def _detect(self):
        cycle_nodes, cycle_edges, wait_for = self.detector.detect()
        self._draw_graph(cycle_nodes, cycle_edges, wait_for)
        if cycle_nodes:
            self.status.config(
                text=f"🔴 DEADLOCK DETECTED\nProcesses: {', '.join(sorted(cycle_nodes))}",
                fg="#ef5350")
        else:
            self.status.config(text="✅ No Deadlock – System is Safe", fg="#66bb6a")

    def _refresh_graph(self):
        _, cycle_edges, wait_for = self.detector.detect()
        cycle_nodes = {p for e in cycle_edges for p in e}
        self._draw_graph(cycle_nodes, cycle_edges, wait_for)

    # ── Drawing ─────────────────────────────────
    def _draw_placeholder(self):
        self.canvas.delete("all")
        W = int(self.canvas.cget("width"))
        H = int(self.canvas.cget("height"))
        self.canvas.create_text(W//2, H//2,
            text="Add processes & resources,\nthen click ▶ DETECT",
            fill="#37474f", font=("Courier",12), justify="center")

    def _draw_graph(self, cycle_nodes, cycle_edges, wait_for):
        self.canvas.delete("all")
        c = self.canvas
        W, H = 540, 480
        procs = self.detector.processes
        ress  = self.detector.resources
        if not procs and not ress:
            self._draw_placeholder(); return

        # Position processes in top semicircle, resources bottom
        pos = {}
        cx, cy = W//2, H//2
        r_p, r_r = 170, 120

        n_p = len(procs)
        for i,p in enumerate(procs):
            angle = math.pi + (math.pi * i/(max(n_p-1,1)))
            pos[p] = (cx + r_p*math.cos(angle), cy + r_p*math.sin(angle)*0.7)

        n_r = len(ress)
        for i,r in enumerate(ress):
            angle = (math.pi * i/(max(n_r-1,1)))
            pos[r] = (cx + r_r*math.cos(angle), cy - r_r*math.sin(angle)*0.7 - 40)

        # Draw wait-for edges
        for pi,neighbours in wait_for.items():
            for pj in neighbours:
                if pi in pos and pj in pos:
                    is_cycle = (pi,pj) in cycle_edges or (pj,pi) in cycle_edges
                    color = "#ef5350" if is_cycle else "#546e7a"
                    width = 2 if is_cycle else 1
                    self._arrow(c, pos[pi], pos[pj], color, width)

        # Draw allocation edges (resource → process, dashed)
        for p in procs:
            for r in ress:
                if self.detector.allocation[p][r] > 0 and r in pos and p in pos:
                    self._dashed_line(c, pos[r], pos[p], "#1e88e5")

        # Draw request edges (process → resource, solid)
        for p in procs:
            for r in ress:
                if self.detector.request[p][r] > 0 and p in pos and r in pos:
                    self._arrow(c, pos[p], pos[r], "#ffa726", 1)

        # Draw nodes
        for p in procs:
            x,y = pos[p]
            in_cycle = p in cycle_nodes
            fill = "#c62828" if in_cycle else "#1a3a4a"
            outline = "#ef5350" if in_cycle else "#00bcd4"
            c.create_oval(x-22,y-22,x+22,y+22, fill=fill, outline=outline, width=2)
            c.create_text(x, y, text=p, fill="white", font=("Courier",9,"bold"))

        for r in ress:
            x,y = pos[r]
            c.create_rectangle(x-22,y-16,x+22,y+16, fill="#1a2a1a", outline="#66bb6a", width=2)
            c.create_text(x, y, text=r, fill="white", font=("Courier",9,"bold"))

        # Legend
        c.create_text(10, H-60, anchor="w", text="● Process   ■ Resource", fill="#546e7a", font=("Courier",8))
        c.create_text(10, H-45, anchor="w", text="→ orange: Request   → blue: Allocation", fill="#546e7a", font=("Courier",8))
        c.create_text(10, H-30, anchor="w", text="→ red: Wait-for (Deadlock cycle)", fill="#546e7a", font=("Courier",8))

    def _arrow(self, c, p1, p2, color, width=1):
        x1,y1 = p1; x2,y2 = p2
        dx,dy = x2-x1, y2-y1
        dist = math.hypot(dx,dy)
        if dist == 0: return
        ux,uy = dx/dist, dy/dist
        sx,sy = x1+ux*24, y1+uy*24
        ex,ey = x2-ux*24, y2-uy*24
        c.create_line(sx,sy,ex,ey, fill=color, width=width, arrow="last",
                      arrowshape=(10,12,4))

    def _dashed_line(self, c, p1, p2, color):
        x1,y1 = p1; x2,y2 = p2
        dx,dy = x2-x1, y2-y1
        dist = math.hypot(dx,dy)
        if dist == 0: return
        ux,uy = dx/dist, dy/dist
        sx,sy = x1+ux*24, y1+uy*24
        ex,ey = x2-ux*24, y2-uy*24
        c.create_line(sx,sy,ex,ey, fill=color, width=1, dash=(5,3), arrow="last",
                      arrowshape=(8,10,3))


if __name__ == "__main__":
    app = App()
    app.mainloop()
