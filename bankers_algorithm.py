import tkinter as tk
from tkinter import ttk, messagebox

# ─────────────────────────────────────────────
#  BANKER'S ALGORITHM  –  Deadlock Avoidance
#  PDC Semester Project  |  Safety Algorithm
# ─────────────────────────────────────────────

class BankersAlgorithm:
    def __init__(self, n_proc, n_res, available, max_need, allocation):
        self.n   = n_proc
        self.m   = n_res
        self.available  = list(available)
        self.max_need   = [list(row) for row in max_need]
        self.allocation = [list(row) for row in allocation]
        if len(self.available) != self.m:
            raise ValueError("Available vector length does not match number of resources")
        if len(self.max_need) != self.n or len(self.allocation) != self.n:
            raise ValueError("Matrix row count does not match number of processes")
        for row in self.max_need + self.allocation:
            if len(row) != self.m:
                raise ValueError("Matrix column count does not match number of resources")
        for i in range(self.n):
            for j in range(self.m):
                if self.max_need[i][j] < self.allocation[i][j]:
                    raise ValueError("Allocation cannot exceed maximum need")
        # need[i][j] = max[i][j] - allocation[i][j]
        self.need = [
            [self.max_need[i][j] - self.allocation[i][j] for j in range(self.m)]
            for i in range(self.n)
        ]

    def is_safe(self):
        work    = list(self.available)
        finish  = [False] * self.n
        sequence = []
        steps    = []   # log of each step

        while len(sequence) < self.n:
            found = False
            for i in range(self.n):
                if not finish[i] and all(self.need[i][j] <= work[j] for j in range(self.m)):
                    # P_i can proceed
                    step = {
                        "process": f"P{i}",
                        "need":    list(self.need[i]),
                        "work_before": list(work),
                        "alloc":   list(self.allocation[i]),
                    }
                    for j in range(self.m):
                        work[j] += self.allocation[i][j]
                    step["work_after"] = list(work)
                    steps.append(step)
                    finish[i] = True
                    sequence.append(f"P{i}")
                    found = True
                    break
            if not found:
                return False, [], steps

        return True, sequence, steps

    def request_resources(self, proc_idx, request):
        """Check if a resource request can be granted safely."""
        i = proc_idx
        if i < 0 or i >= self.n:
            return False, "Invalid process index!"
        if len(request) != self.m:
            return False, "Request length does not match number of resources!"
        if any(x < 0 for x in request):
            return False, "Request values must be non-negative!"
        # Check request <= need
        if any(request[j] > self.need[i][j] for j in range(self.m)):
            return False, "Request exceeds maximum need!"
        # Check request <= available
        if any(request[j] > self.available[j] for j in range(self.m)):
            return False, "Resources not available – process must wait."
        # Pretend to allocate
        for j in range(self.m):
            self.available[j]    -= request[j]
            self.allocation[i][j] += request[j]
            self.need[i][j]       -= request[j]
        safe, seq, _ = self.is_safe()
        if safe:
            return True, f"Request GRANTED ✅ — Safe sequence: {' → '.join(seq)}"
        else:
            # Roll back
            for j in range(self.m):
                self.available[j]    += request[j]
                self.allocation[i][j] -= request[j]
                self.need[i][j]       += request[j]
            return False, "Request DENIED ❌ — Would lead to unsafe state!"


# ─────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────

class App(tk.Tk):
    COLORS = {
        "bg":       "#0f1117",
        "panel":    "#161b22",
        "accent":   "#00bcd4",
        "safe":     "#66bb6a",
        "danger":   "#ef5350",
        "text":     "#cfd8dc",
        "dim":      "#546e7a",
        "entry_bg": "#1e2730",
        "header":   "#00e5ff",
        "row_even": "#161b22",
        "row_odd":  "#1a2432",
    }

    def __init__(self):
        super().__init__()
        self.title("Banker's Algorithm – Deadlock Avoidance")
        self.configure(bg=self.COLORS["bg"])
        self.resizable(True, True)
        self.banker = None
        self._build_setup_screen()

    # ════════════════════════════════════════════
    #  SETUP SCREEN
    # ════════════════════════════════════════════
    def _build_setup_screen(self):
        self._clear()
        C = self.COLORS

        tk.Label(self, text="🏦  BANKER'S ALGORITHM", font=("Courier",16,"bold"),
                 bg=C["bg"], fg=C["header"]).pack(pady=(16,0))
        tk.Label(self, text="Deadlock Avoidance  |  Safety Algorithm  |  PDC Project",
                 font=("Courier",9), bg=C["bg"], fg=C["dim"]).pack()

        frame = tk.Frame(self, bg=C["panel"], padx=20, pady=20)
        frame.pack(pady=16, padx=30)

        def lbl(parent, text, row, col, **kw):
            tk.Label(parent, text=text, bg=C["panel"], fg=C["text"],
                     font=("Courier",10), **kw).grid(row=row, column=col, sticky="w", padx=6, pady=4)

        lbl(frame, "Number of Processes:", 0, 0)
        self.n_proc = self._entry(frame, w=5); self.n_proc.grid(row=0,column=1,padx=6)

        lbl(frame, "Number of Resources:", 1, 0)
        self.n_res = self._entry(frame, w=5); self.n_res.grid(row=1,column=1,padx=6)

        btn_row = tk.Frame(frame, bg=C["panel"]); btn_row.grid(row=2,column=0,columnspan=2,pady=10)
        self._btn(btn_row,"▶  Setup Matrix", self._build_matrix_screen, accent=True).pack(side="left",padx=4)
        self._btn(btn_row,"Load Demo (3P × 3R)", self._load_demo).pack(side="left",padx=4)

    # ════════════════════════════════════════════
    #  MATRIX INPUT SCREEN
    # ════════════════════════════════════════════
    def _build_matrix_screen(self):
        try:
            n = int(self.n_proc.get())
            m = int(self.n_res.get())
            assert 1 <= n <= 8 and 1 <= m <= 6
        except:
            messagebox.showerror("Error","Enter valid numbers (Processes 1-8, Resources 1-6)")
            return
        self._render_matrix(n, m)

    def _render_matrix(self, n, m):
        self._clear()
        C = self.COLORS
        self.n, self.m = n, m

        tk.Label(self, text="🏦  BANKER'S ALGORITHM", font=("Courier",14,"bold"),
                 bg=C["bg"], fg=C["header"]).pack(pady=(10,0))

        outer = tk.Frame(self, bg=C["bg"])
        outer.pack(fill="both", expand=True, padx=14, pady=8)

        # ── Available ──
        avail_f = tk.Frame(outer, bg=C["panel"], padx=10, pady=8)
        avail_f.pack(fill="x", pady=(0,6))
        tk.Label(avail_f, text="AVAILABLE RESOURCES", font=("Courier",9,"bold"),
                 bg=C["panel"], fg=C["dim"]).grid(row=0,column=0,columnspan=m+1,sticky="w")
        for j in range(m):
            tk.Label(avail_f, text=f"R{j}", bg=C["panel"], fg=C["accent"],
                     font=("Courier",9,"bold"), width=5).grid(row=1,column=j,padx=3)
        self.avail_entries = []
        for j in range(m):
            e = self._entry(avail_f, w=5); e.grid(row=2,column=j,padx=3,pady=2)
            self.avail_entries.append(e)

        # ── Tables frame ──
        tables = tk.Frame(outer, bg=C["bg"])
        tables.pack(fill="both", expand=True)

        self.max_entries   = []
        self.alloc_entries = []

        for title, store, col_off in [("MAX NEED", self.max_entries, 0),
                                      ("ALLOCATION", self.alloc_entries, 1)]:
            tf = tk.Frame(tables, bg=C["panel"], padx=8, pady=8)
            tf.grid(row=0, column=col_off, padx=4, sticky="nsew")
            tables.columnconfigure(col_off, weight=1)

            tk.Label(tf, text=title, font=("Courier",9,"bold"),
                     bg=C["panel"], fg=C["dim"]).grid(row=0,column=0,columnspan=m+1,sticky="w")

            tk.Label(tf, text="", bg=C["panel"], width=4).grid(row=1,column=0)
            for j in range(m):
                tk.Label(tf, text=f"R{j}", bg=C["panel"], fg=C["accent"],
                         font=("Courier",9,"bold"), width=5).grid(row=1,column=j+1,padx=2)

            row_entries = []
            for i in range(n):
                tk.Label(tf, text=f"P{i}", bg=C["panel"], fg=C["text"],
                         font=("Courier",9,"bold"), width=4).grid(row=i+2,column=0,pady=2)
                col_entries = []
                for j in range(m):
                    e = self._entry(tf, w=5); e.grid(row=i+2,column=j+1,padx=2,pady=1)
                    col_entries.append(e)
                row_entries.append(col_entries)
            store.extend(row_entries)

        # ── Buttons ──
        btn_row = tk.Frame(outer, bg=C["bg"]); btn_row.pack(pady=8)
        self._btn(btn_row,"◀ Back", self._build_setup_screen).pack(side="left",padx=4)
        self._btn(btn_row,"▶  Run Safety Check", self._run_safety, accent=True).pack(side="left",padx=4)

    # ════════════════════════════════════════════
    #  RUN SAFETY CHECK → RESULTS SCREEN
    # ════════════════════════════════════════════
    def _run_safety(self):
        try:
            avail = [int(e.get()) for e in self.avail_entries]
            max_m = [[int(self.max_entries[i][j].get()) for j in range(self.m)] for i in range(self.n)]
            alloc = [[int(self.alloc_entries[i][j].get()) for j in range(self.m)] for i in range(self.n)]
        except:
            messagebox.showerror("Error","Fill all cells with integers")
            return

        self.banker = BankersAlgorithm(self.n, self.m, avail, max_m, alloc)
        safe, sequence, steps = self.banker.is_safe()
        self._show_results(safe, sequence, steps)

    def _show_results(self, safe, sequence, steps):
        self._clear()
        C = self.COLORS
        n, m = self.n, self.m

        tk.Label(self, text="🏦  BANKER'S ALGORITHM – RESULTS", font=("Courier",14,"bold"),
                 bg=C["bg"], fg=C["header"]).pack(pady=(12,0))

        # ── Verdict ──
        verdict_color = C["safe"] if safe else C["danger"]
        verdict_text  = ("✅  SYSTEM IS IN SAFE STATE\n" + "  →  ".join(sequence)
                         if safe else "❌  SYSTEM IS IN UNSAFE STATE\nDeadlock may occur!")
        tk.Label(self, text=verdict_text, font=("Courier",11,"bold"),
                 bg=C["bg"], fg=verdict_color, justify="center").pack(pady=8)

        # ── Step table ──
        sf = tk.Frame(self, bg=C["panel"], padx=10, pady=10)
        sf.pack(fill="x", padx=20, pady=4)
        tk.Label(sf, text="STEP-BY-STEP EXECUTION", font=("Courier",9,"bold"),
                 bg=C["panel"], fg=C["dim"]).pack(anchor="w")

        cols = ["Step","Process","Need","Work (before)","Allocation","Work (after)"]
        tree = ttk.Treeview(sf, columns=cols, show="headings", height=min(len(steps)+1,7))
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="center")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=C["row_even"], foreground=C["text"],
                        fieldbackground=C["row_even"], font=("Courier",9), rowheight=24)
        style.configure("Treeview.Heading", background=C["panel"], foreground=C["accent"],
                        font=("Courier",9,"bold"))
        tree.tag_configure("odd", background=C["row_odd"])

        for idx, s in enumerate(steps):
            tag = "odd" if idx%2 else ""
            tree.insert("", "end", values=(
                idx+1, s["process"],
                str(s["need"]), str(s["work_before"]),
                str(s["alloc"]), str(s["work_after"])
            ), tags=(tag,))
        tree.pack(fill="x")

        # ── Need matrix ──
        nm_f = tk.Frame(self, bg=C["panel"], padx=10, pady=8)
        nm_f.pack(fill="x", padx=20, pady=4)
        tk.Label(nm_f, text="NEED MATRIX  (Max − Allocation)", font=("Courier",9,"bold"),
                 bg=C["panel"], fg=C["dim"]).grid(row=0,column=0,columnspan=m+2,sticky="w")

        tk.Label(nm_f, text="", bg=C["panel"],width=5).grid(row=1,column=0)
        for j in range(m):
            tk.Label(nm_f, text=f"R{j}", bg=C["panel"], fg=C["accent"],
                     font=("Courier",9,"bold"),width=6).grid(row=1,column=j+1)

        for i in range(n):
            tk.Label(nm_f, text=f"P{i}", bg=C["panel"], fg=C["text"],
                     font=("Courier",9,"bold"),width=5).grid(row=i+2,column=0)
            for j in range(m):
                val = self.banker.need[i][j]
                clr = C["danger"] if val < 0 else C["text"]
                tk.Label(nm_f, text=str(val), bg=C["panel"], fg=clr,
                         font=("Courier",9),width=6).grid(row=i+2,column=j+1)

        # ── Resource Request Simulator ──
        rr_f = tk.Frame(self, bg=C["panel"], padx=10, pady=8)
        rr_f.pack(fill="x", padx=20, pady=4)
        tk.Label(rr_f, text="RESOURCE REQUEST SIMULATOR", font=("Courier",9,"bold"),
                 bg=C["panel"], fg=C["dim"]).grid(row=0,column=0,columnspan=10,sticky="w")

        tk.Label(rr_f, text="Process (0-based):", bg=C["panel"], fg=C["text"],
                 font=("Courier",9)).grid(row=1,column=0,padx=4,pady=4)
        self.req_proc = self._entry(rr_f, w=4); self.req_proc.grid(row=1,column=1,padx=4)

        tk.Label(rr_f, text="Request (space-separated):", bg=C["panel"], fg=C["text"],
                 font=("Courier",9)).grid(row=1,column=2,padx=4)
        self.req_vals = self._entry(rr_f, w=18); self.req_vals.grid(row=1,column=3,padx=4)
        self._btn(rr_f,"Check Request", self._check_request, accent=True).grid(row=1,column=4,padx=6)

        self.req_result = tk.Label(rr_f, text="", font=("Courier",10,"bold"),
                                   bg=C["panel"], fg=C["safe"])
        self.req_result.grid(row=2,column=0,columnspan=10,pady=4)

        # ── Back button ──
        btn_row = tk.Frame(self, bg=C["bg"]); btn_row.pack(pady=6)
        self._btn(btn_row,"◀ Back to Setup", self._build_setup_screen).pack(side="left",padx=4)
        self._btn(btn_row,"◀ Edit Matrix", lambda: self._render_matrix(n,m)).pack(side="left",padx=4)

    def _check_request(self):
        try:
            proc = int(self.req_proc.get())
            req  = list(map(int, self.req_vals.get().split()))
            assert len(req) == self.m
        except:
            self.req_result.config(text="Invalid input – enter process index and space-separated integers",
                                   fg=self.COLORS["danger"]); return
        granted, msg = self.banker.request_resources(proc, req)
        color = self.COLORS["safe"] if granted else self.COLORS["danger"]
        self.req_result.config(text=msg, fg=color)

    # ── Demo ────────────────────────────────────
    def _load_demo(self):
        self._render_matrix(3, 3)
        demo_avail = [3, 3, 2]
        demo_max   = [[7,5,3],[3,2,2],[9,0,2]]
        demo_alloc = [[0,1,0],[2,0,0],[3,0,2]]

        for j, v in enumerate(demo_avail):
            self.avail_entries[j].insert(0, str(v))
        for i in range(3):
            for j in range(3):
                self.max_entries[i][j].insert(0, str(demo_max[i][j]))
                self.alloc_entries[i][j].insert(0, str(demo_alloc[i][j]))
        self._run_safety()

    # ── Helpers ─────────────────────────────────
    def _clear(self):
        for w in self.winfo_children(): w.destroy()

    def _entry(self, parent, w=8):
        return tk.Entry(parent, width=w, bg=self.COLORS["entry_bg"], fg=self.COLORS["text"],
                        insertbackground="white", relief="flat",
                        font=("Courier",9), bd=4)

    def _btn(self, parent, text, cmd, accent=False):
        C = self.COLORS
        bg = C["accent"] if accent else "#1e3a4a"
        fg = "#0d1117" if accent else "#90caf9"
        return tk.Button(parent, text=text, command=cmd,
                         bg=bg, fg=fg, activebackground="#4dd0e1",
                         font=("Courier",9,"bold"), relief="flat",
                         padx=8, pady=4, cursor="hand2")


if __name__ == "__main__":
    app = App()
    app.mainloop()
