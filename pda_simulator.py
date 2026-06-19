"""
PDA Simulator — Tugas Praktikum #3
Mesin Pushdown Automata untuk Bahasa aⁿbⁿ
Teknik Informatika ITS — Otomata Pertemuan VII
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time

# ─────────────────────────────────────────────
#  PDA ENGINE
# ─────────────────────────────────────────────

STATES = ["START", "READ_A", "READ_B", "ACCEPTED", "REJECTED"]
HALT_STATES = {"ACCEPTED", "REJECTED"}
BOTTOM = "Z"  # bottom-of-stack marker


def run_pda(input_string: str):
    """
    Jalankan PDA untuk bahasa aⁿbⁿ.
    Kembalikan list of step-dict yang merekam setiap transisi.
    """
    steps = []
    stack = [BOTTOM]
    state = "START"

    def log(read_char, action, next_state, stack_snap):
        steps.append({
            "state": state,
            "read": read_char,
            "action": action,
            "next_state": next_state,
            "stack": list(stack_snap),
            "head_pos": len(steps),
        })

    chars = list(input_string)
    i = 0

    # Tolak string kosong
    if not input_string:
        log("ε", "—", "REJECTED", stack)
        return steps, "REJECTED"

    while i < len(chars):
        ch = chars[i]
        top = stack[-1] if stack else None

        if state == "START":
            if ch == 'a' and top == BOTTOM:
                stack.append('A')
                next_s = "READ_A"
                log(ch, f"PUSH(A)", next_s, stack)
                state = next_s
                i += 1
            else:
                next_s = "REJECTED"
                log(ch, "—", next_s, stack)
                state = next_s
                break

        elif state == "READ_A":
            if ch == 'a':
                stack.append('A')
                next_s = "READ_A"
                log(ch, "PUSH(A)", next_s, stack)
                state = next_s
                i += 1
            elif ch == 'b' and top == 'A':
                stack.pop()
                next_s = "READ_B"
                log(ch, "POP(A)", next_s, stack)
                state = next_s
                i += 1
            else:
                next_s = "REJECTED"
                log(ch, "—", next_s, stack)
                state = next_s
                break

        elif state == "READ_B":
            if ch == 'b' and top == 'A':
                stack.pop()
                next_s = "READ_B"
                log(ch, "POP(A)", next_s, stack)
                state = next_s
                i += 1
            elif ch == 'b' and top == BOTTOM:
                # too many b's → reject
                next_s = "REJECTED"
                log(ch, "—", next_s, stack)
                state = next_s
                break
            else:
                next_s = "REJECTED"
                log(ch, "—", next_s, stack)
                state = next_s
                break

    # Check end condition
    if state == "READ_B" and i == len(chars):
        # Stack harus hanya berisi BOTTOM
        if stack == [BOTTOM]:
            state = "ACCEPTED"
            log("ε", "HALT", "ACCEPTED", stack)
        else:
            state = "REJECTED"
            log("ε", "HALT", "REJECTED", stack)
    elif state == "READ_A" and i == len(chars):
        # Belum ketemu 'b' → reject
        state = "REJECTED"
        log("ε", "HALT", "REJECTED", stack)

    return steps, state


# ─────────────────────────────────────────────
#  COLORS & FONTS
# ─────────────────────────────────────────────

BG_DARK    = "#0f1117"
BG_PANEL   = "#1a1d27"
BG_CARD    = "#22263a"
BG_INPUT   = "#2a2f47"

ACCENT     = "#6c63ff"   # purple
ACCENT2    = "#00d4aa"   # teal
RED        = "#ff4d6d"
GREEN      = "#00e5a0"
YELLOW     = "#ffd166"
GRAY       = "#8892b0"
WHITE      = "#e6e6f0"
ORANGE     = "#ff9f43"

FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_LABEL  = ("Segoe UI", 10, "bold")
FONT_MONO   = ("Consolas", 13, "bold")
FONT_SMALL  = ("Segoe UI", 9)
FONT_LOG    = ("Consolas", 9)
FONT_STATE  = ("Segoe UI", 10, "bold")
FONT_HUGE   = ("Segoe UI", 36, "bold")


# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────

class PDASimulator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PDA Simulator — aⁿbⁿ Language")
        self.configure(bg=BG_DARK)
        self.resizable(True, True)
        self.minsize(900, 680)

        self._steps = []
        self._current_step = -1
        self._final_result = None
        self._auto_job = None

        self._build_ui()
        self.after(100, self._draw_state_diagram)

    # ── UI BUILD ──────────────────────────────

    def _build_ui(self):
        # ── Title Bar
        title_bar = tk.Frame(self, bg=BG_DARK, pady=10)
        title_bar.pack(fill="x", padx=20, pady=(15, 0))

        tk.Label(title_bar, text="🤖", font=("Segoe UI Emoji", 28),
                 bg=BG_DARK, fg=ACCENT).pack(side="left")
        tk.Label(title_bar, text="  PDA Simulator", font=FONT_TITLE,
                 bg=BG_DARK, fg=WHITE).pack(side="left")
        sub = tk.Label(title_bar, text="  —  Bahasa aⁿbⁿ  |  Tugas Praktikum #3  |  Teknik Informatika ITS",
                       font=("Segoe UI", 10), bg=BG_DARK, fg=GRAY)
        sub.pack(side="left", pady=(8, 0))

        # ── Main body
        body = tk.Frame(self, bg=BG_DARK)
        body.pack(fill="both", expand=True, padx=20, pady=10)

        # Left column
        left = tk.Frame(body, bg=BG_DARK)
        left.pack(side="left", fill="both", expand=True)

        # Right column
        right = tk.Frame(body, bg=BG_DARK, width=300)
        right.pack(side="right", fill="y", padx=(14, 0))
        right.pack_propagate(False)

        self._build_input_section(left)
        self._build_tape_section(left)
        self._build_diagram_section(left)
        self._build_log_section(left)
        self._build_stack_panel(right)
        self._build_info_panel(right)

    def _card(self, parent, title="", pady_inner=10, padx_inner=14):
        wrapper = tk.Frame(parent, bg=BG_PANEL, bd=0, highlightthickness=1,
                           highlightbackground=BG_CARD)
        wrapper.pack(fill="x", pady=6)
        if title:
            tk.Label(wrapper, text=title, font=("Segoe UI", 9, "bold"),
                     bg=BG_PANEL, fg=GRAY).pack(anchor="w", padx=padx_inner, pady=(8, 2))
        inner = tk.Frame(wrapper, bg=BG_PANEL)
        inner.pack(fill="x", padx=padx_inner, pady=(0, pady_inner))
        return inner

    # ── INPUT SECTION ──────────────────────────

    def _build_input_section(self, parent):
        card = self._card(parent, "INPUT STRING")

        row = tk.Frame(card, bg=BG_PANEL)
        row.pack(fill="x")

        self._input_var = tk.StringVar()
        entry = tk.Entry(row, textvariable=self._input_var,
                         font=FONT_MONO, bg=BG_INPUT, fg=WHITE,
                         insertbackground=ACCENT, relief="flat",
                         bd=0, highlightthickness=2,
                         highlightbackground=BG_CARD,
                         highlightcolor=ACCENT)
        entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        entry.bind("<Return>", lambda e: self._start_simulation())

        self._btn_step = tk.Button(row, text="▶ Step", font=FONT_LABEL,
                                   bg=ACCENT, fg=WHITE, relief="flat",
                                   padx=14, pady=6, cursor="hand2",
                                   activebackground="#5a52e0",
                                   command=self._step_forward)
        self._btn_step.pack(side="left", padx=(0, 6))

        self._btn_auto = tk.Button(row, text="⚡ Auto", font=FONT_LABEL,
                                   bg=ACCENT2, fg=BG_DARK, relief="flat",
                                   padx=14, pady=6, cursor="hand2",
                                   activebackground="#00b890",
                                   command=self._toggle_auto)
        self._btn_auto.pack(side="left", padx=(0, 6))

        self._btn_reset = tk.Button(row, text="↺ Reset", font=FONT_LABEL,
                                    bg=BG_CARD, fg=WHITE, relief="flat",
                                    padx=14, pady=6, cursor="hand2",
                                    activebackground=BG_INPUT,
                                    command=self._reset)
        self._btn_reset.pack(side="left")

        # Speed slider
        speed_row = tk.Frame(card, bg=BG_PANEL)
        speed_row.pack(fill="x", pady=(8, 0))

        tk.Label(speed_row, text="Speed:", font=FONT_SMALL, bg=BG_PANEL, fg=GRAY).pack(side="left")
        self._speed_var = tk.IntVar(value=5)
        speed_slider = ttk.Scale(speed_row, from_=1, to=10,
                                 variable=self._speed_var, orient="horizontal",
                                 length=120)
        speed_slider.pack(side="left", padx=8)

        tk.Label(speed_row, text="Preset:", font=FONT_SMALL, bg=BG_PANEL, fg=GRAY).pack(side="left", padx=(16, 4))
        presets = [("aaabbb", GREEN), ("aabb", GREEN), ("ab", GREEN),
                   ("aaabaa", RED), ("abab", RED), ("bba", RED)]
        for val, color in presets:
            b = tk.Button(speed_row, text=val, font=("Consolas", 9, "bold"),
                          bg=BG_CARD, fg=color, relief="flat",
                          padx=6, pady=2, cursor="hand2",
                          activebackground=BG_INPUT,
                          command=lambda v=val: self._load_preset(v))
            b.pack(side="left", padx=2)

    # ── INPUT TAPE SECTION ─────────────────────

    def _build_tape_section(self, parent):
        card = self._card(parent, "INPUT TAPE & CURRENT STATE", pady_inner=12)

        row = tk.Frame(card, bg=BG_PANEL)
        row.pack(fill="x")

        # Tape canvas
        self._tape_canvas = tk.Canvas(row, bg=BG_PANEL, height=64,
                                      highlightthickness=0)
        self._tape_canvas.pack(side="left", fill="x", expand=True)

        # Current state badge
        self._state_frame = tk.Frame(row, bg=BG_PANEL)
        self._state_frame.pack(side="right", padx=(12, 0))
        tk.Label(self._state_frame, text="STATE", font=("Segoe UI", 8, "bold"),
                 bg=BG_PANEL, fg=GRAY).pack()
        self._state_label = tk.Label(self._state_frame, text="—",
                                     font=("Segoe UI", 13, "bold"),
                                     bg=BG_CARD, fg=WHITE, padx=12, pady=4,
                                     relief="flat", width=10)
        self._state_label.pack()

    # ── STATE DIAGRAM ──────────────────────────

    def _build_diagram_section(self, parent):
        card = self._card(parent, "STATE DIAGRAM", pady_inner=10)
        self._diagram_canvas = tk.Canvas(card, bg=BG_PANEL, height=210,
                                         highlightthickness=0)
        self._diagram_canvas.pack(fill="x", expand=True)
        self._diagram_canvas.bind("<Configure>", lambda e: self._draw_state_diagram())

    def _draw_state_diagram(self):
        c = self._diagram_canvas
        c.delete("all")
        W = c.winfo_width()
        if W < 10:
            W = 860
        H = 160

        colors = {
            "START":    ACCENT,
            "READ_A":   YELLOW,
            "READ_B":   ORANGE,
            "ACCEPTED": GREEN,
            "REJECTED": RED,
        }

        r = 28           # node radius
        row_y  = 90      # top row Y (main flow) — pushed down to give self-loops room
        rej_y  = 178     # bottom row Y (REJECTED)

        # ── Position of each node ────────────────
        # 4 main states evenly spaced across full width
        main_nodes = ["START", "READ_A", "READ_B", "ACCEPTED"]
        margin = 60
        gap = (W - 2 * margin) / (len(main_nodes) - 1)
        cx = {nd: int(margin + i * gap) for i, nd in enumerate(main_nodes)}
        # REJECTED sits centered between READ_A and READ_B
        cx["REJECTED"] = (cx["READ_A"] + cx["READ_B"]) // 2

        active = getattr(self, '_active_state', None)

        # ── Helper: label with dark pill background ───
        def arc_label(x, y, text, color):
            t = c.create_text(x, y, text=text, fill=color,
                              font=("Consolas", 8, "bold"), anchor="center")
            bb = c.bbox(t)
            if bb:
                pad = 3
                c.create_rectangle(bb[0]-pad, bb[1]-pad, bb[2]+pad, bb[3]+pad,
                                   fill=BG_PANEL, outline="", width=0)
                c.lift(t)

        # ── Helper: straight horizontal arrow ────────
        def h_arrow(x1, x2, y, color, label, label_dy=-14):
            c.create_line(x1 + r, y, x2 - r, y,
                          fill=color, width=1.5,
                          arrow="last", arrowshape=(9, 11, 4))
            arc_label((x1 + x2) // 2, y + label_dy, label, color)

        # ── Helper: self-loop above a node ───────────
        def self_loop(x, y, color, label):
            lx, ly = x - 22, y - r - 2
            rx, ry = x + 22, y - r - 44
            c.create_arc(lx, ry, rx, ly,
                         start=20, extent=300, style="arc",
                         outline=color, width=1.5)
            # arrowhead at bottom-right of arc
            c.create_polygon(x + 18, y - r - 6,
                             x + 12, y - r - 2,
                             x + 22, y - r,
                             fill=color, outline="")
            arc_label(x, ry - 10, label, color)

        # ── Helper: vertical drop arrow to REJECTED ──
        def drop_arrow(src_node, label):
            x1 = cx[src_node]
            x2 = cx["REJECTED"]
            y1 = row_y + r
            y2 = rej_y - r
            # Slight diagonal
            c.create_line(x1, y1, x2, y2,
                          fill=RED, width=1.5, dash=(5, 3),
                          arrow="last", arrowshape=(9, 11, 4))
            mx = (x1 + x2) // 2
            my = (y1 + y2) // 2
            arc_label(mx + (10 if x1 < x2 else -10), my, label, RED)

        # ── Draw all edges ────────────────────────────
        # Main flow horizontal arrows
        h_arrow(cx["START"],  cx["READ_A"],   row_y, GRAY,    "a, push A")
        h_arrow(cx["READ_A"], cx["READ_B"],   row_y, GRAY,    "b, pop A")
        h_arrow(cx["READ_B"], cx["ACCEPTED"], row_y, GREEN,   "ε, stack=Z")

        # Self-loops
        self_loop(cx["READ_A"], row_y, YELLOW, "a, push A")
        self_loop(cx["READ_B"], row_y, ORANGE, "b, pop A")

        # Drop arrows to REJECTED
        drop_arrow("READ_A", "error")
        drop_arrow("READ_B", "error")

        # ── Draw all nodes ────────────────────────────
        all_nodes = [("START", row_y), ("READ_A", row_y),
                     ("READ_B", row_y), ("ACCEPTED", row_y),
                     ("REJECTED", rej_y)]

        for nd, ny in all_nodes:
            x = cx[nd]
            col = colors[nd]
            is_active = (nd == active)
            fill_col = col if is_active else BG_CARD
            outline_w = 3 if is_active else 1.5
            text_col = BG_DARK if is_active else col

            c.create_oval(x - r, ny - r, x + r, ny + r,
                          fill=fill_col, outline=col, width=outline_w)

            # Double ring for halt states
            if nd in HALT_STATES:
                c.create_oval(x - r + 4, ny - r + 4,
                              x + r - 4, ny + r - 4,
                              outline=col, width=1.5, fill="")

            name = nd.replace("_", "\n")
            c.create_text(x, ny, text=name, fill=text_col,
                          font=("Segoe UI", 7, "bold"), justify="center")

    # ── LOG SECTION ────────────────────────────

    def _build_log_section(self, parent):
        card = tk.Frame(parent, bg=BG_PANEL, bd=0, highlightthickness=1,
                        highlightbackground=BG_CARD)
        card.pack(fill="both", expand=True, pady=6)

        tk.Label(card, text="EXECUTION LOG", font=("Segoe UI", 9, "bold"),
                 bg=BG_PANEL, fg=GRAY).pack(anchor="w", padx=14, pady=(8, 2))

        log_frame = tk.Frame(card, bg=BG_PANEL)
        log_frame.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        scroll = tk.Scrollbar(log_frame)
        scroll.pack(side="right", fill="y")

        self._log_text = tk.Text(log_frame, font=FONT_LOG, bg=BG_INPUT,
                                 fg=WHITE, relief="flat", bd=0,
                                 height=6, yscrollcommand=scroll.set,
                                 state="disabled", insertbackground=ACCENT)
        self._log_text.pack(fill="both", expand=True)
        scroll.config(command=self._log_text.yview)

        # Tag colors
        self._log_text.tag_configure("step",     foreground=GRAY)
        self._log_text.tag_configure("accepted", foreground=GREEN)
        self._log_text.tag_configure("rejected", foreground=RED)
        self._log_text.tag_configure("push",     foreground=ACCENT)
        self._log_text.tag_configure("pop",      foreground=ORANGE)
        self._log_text.tag_configure("header",   foreground=YELLOW, font=("Consolas", 9, "bold"))

    # ── STACK PANEL ────────────────────────────

    def _build_stack_panel(self, parent):
        frame = tk.Frame(parent, bg=BG_PANEL, bd=0, highlightthickness=1,
                         highlightbackground=BG_CARD)
        frame.pack(fill="x", pady=(0, 8))

        tk.Label(frame, text="PUSHDOWN STACK", font=("Segoe UI", 9, "bold"),
                 bg=BG_PANEL, fg=GRAY).pack(anchor="w", padx=16, pady=(10, 4))

        self._stack_canvas = tk.Canvas(frame, bg=BG_PANEL, width=270, height=280,
                                       highlightthickness=0)
        self._stack_canvas.pack(padx=14, pady=(0, 14))
        self._draw_stack([BOTTOM])

    def _draw_stack(self, stack):
        c = self._stack_canvas
        c.delete("all")
        W  = 270
        H  = 280
        cell_h = 36
        cell_w = 190
        x0 = (W - cell_w) // 2
        max_show = 7          # show up to 7 cells

        # ── depth badge (top-right corner) ──────
        depth = len(stack) - 1   # exclude bottom marker Z
        c.create_text(W - 6, 6, text=f"depth: {depth}",
                      fill=GRAY, font=("Segoe UI", 8), anchor="ne")

        # ── "▼ TOP" label ───────────────────────
        c.create_text(W // 2, 18, text="▼  TOP",
                      fill=ACCENT, font=("Segoe UI", 8, "bold"))

        # determine which items to show
        hidden = max(0, len(stack) - max_show)
        visible = stack[hidden:]
        n = len(visible)
        base_y = H - 10          # bottom of the lowest cell

        if hidden > 0:
            top_of_cells = base_y - n * cell_h
            c.create_text(W // 2, top_of_cells - 14,
                          text=f"⋮  +{hidden} more below",
                          fill=GRAY, font=("Segoe UI", 8, "italic"))

        # Color palette for intermediate items (index 1 = just above Z)
        MID_FILL    = "#3a4060"   # clearly visible against BG_PANEL
        MID_OUTLINE = "#5a6080"

        for i, item in enumerate(visible):
            y2 = base_y - i * cell_h
            y1 = y2 - cell_h
            is_top    = (i == len(visible) - 1)
            is_bottom = (item == BOTTOM)

            # ── colors ──────────────────────────
            if is_bottom:
                fill_c    = "#4a4a5a"
                outline_c = GRAY
                text_c    = WHITE
                lw        = 1
            elif is_top:
                fill_c    = ACCENT
                outline_c = WHITE
                text_c    = WHITE
                lw        = 2
            else:
                fill_c    = MID_FILL
                outline_c = MID_OUTLINE
                text_c    = WHITE
                lw        = 1

            c.create_rectangle(x0, y1, x0 + cell_w, y2,
                               fill=fill_c, outline=outline_c, width=lw)

            # item label
            c.create_text(x0 + cell_w // 2, (y1 + y2) // 2,
                          text=item, fill=text_c, font=FONT_MONO)

            # index number on the left
            abs_idx = hidden + i
            c.create_text(x0 - 8, (y1 + y2) // 2,
                          text=str(abs_idx), fill=GRAY,
                          font=("Consolas", 8), anchor="e")

        # ── "← top" badge next to top cell ──────
        if n > 0:
            top_i = len(visible) - 1
            top_y_mid = base_y - top_i * cell_h - cell_h // 2
            is_only_bottom = (visible[-1] == BOTTOM)
            if not is_only_bottom:
                c.create_text(x0 + cell_w + 6, top_y_mid,
                              text="◄ top", fill=ACCENT,
                              font=("Segoe UI", 8, "bold"), anchor="w")

        # ── bottom line ──────────────────────────
        c.create_line(x0 - 10, base_y, x0 + cell_w + 10, base_y,
                      fill=GRAY, width=2)

    # ── INFO PANEL ─────────────────────────────

    def _build_info_panel(self, parent):
        frame = tk.Frame(parent, bg=BG_PANEL, bd=0, highlightthickness=1,
                         highlightbackground=BG_CARD)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="RESULT", font=("Segoe UI", 9, "bold"),
                 bg=BG_PANEL, fg=GRAY).pack(anchor="w", padx=16, pady=(10, 4))

        self._result_label = tk.Label(frame, text="—", font=FONT_HUGE,
                                      bg=BG_PANEL, fg=GRAY)
        self._result_label.pack(pady=(10, 4))

        self._result_sub = tk.Label(frame, text="Masukkan string\ndan tekan ▶ Step",
                                    font=("Segoe UI", 9), bg=BG_PANEL, fg=GRAY,
                                    justify="center")
        self._result_sub.pack(pady=(0, 10))

        # Step counter
        self._step_label = tk.Label(frame, text="Step: 0 / 0",
                                    font=FONT_SMALL, bg=BG_PANEL, fg=GRAY)
        self._step_label.pack(pady=(0, 8))

        # PDA Info
        info = tk.Frame(frame, bg=BG_PANEL)
        info.pack(fill="x", padx=10, pady=(4, 10))

        rules = [
            ("Σ", "{a, b}"),
            ("Γ", "{A, Z}"),
            ("Q", "START, READ_A, READ_B"),
            ("F", "ACCEPTED"),
        ]
        for k, v in rules:
            row = tk.Frame(info, bg=BG_PANEL)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"{k}:", font=("Consolas", 9, "bold"),
                     bg=BG_PANEL, fg=ACCENT, width=4, anchor="w").pack(side="left")
            tk.Label(row, text=v, font=("Consolas", 9),
                     bg=BG_PANEL, fg=WHITE, anchor="w").pack(side="left")

    # ─────────────────────────────────────────
    #  SIMULATION CONTROL
    # ─────────────────────────────────────────

    def _start_simulation(self):
        self._stop_auto()
        s = self._input_var.get().strip()
        self._steps, self._final_result = run_pda(s)
        self._current_step = -1
        self._active_state = "START"
        self._draw_state_diagram()
        self._draw_stack([BOTTOM])
        self._update_tape(s, -1)
        self._update_state_label("START")
        self._update_result("—", GRAY)
        self._step_label.config(text=f"Step: 0 / {len(self._steps)}")
        self._clear_log()
        self._log_write(f"▶ Input: '{s}'  |  Total langkah: {len(self._steps)}\n", "header")

    def _step_forward(self):
        if not self._steps:
            self._start_simulation()
            return

        if self._current_step >= len(self._steps) - 1:
            # Already at end
            self._show_final()
            return

        self._current_step += 1
        step = self._steps[self._current_step]

        # Update visuals
        inp = self._input_var.get().strip()
        self._update_tape(inp, step["head_pos"])
        self._draw_stack(step["stack"])
        self._active_state = step["next_state"]
        self._draw_state_diagram()
        self._update_state_label(step["next_state"])
        self._step_label.config(text=f"Step: {self._current_step + 1} / {len(self._steps)}")

        # Log
        action_col = "push" if "PUSH" in step["action"] else "pop" if "POP" in step["action"] else "step"
        read_str = f"'{step['read']}'" if step['read'] != 'ε' else 'ε'
        self._log_write(
            f"[{self._current_step + 1:2d}] State={step['state']:8s} | "
            f"Read={read_str:4s} | "
            f"Action={step['action']:10s} | → {step['next_state']}\n",
            action_col
        )

        # If final step
        if self._current_step == len(self._steps) - 1:
            self._show_final()

    def _show_final(self):
        self._stop_auto()
        res = self._final_result
        if res == "ACCEPTED":
            self._update_result("✓\nACCEPTED", GREEN)
            self._result_sub.config(text="String diterima!\naⁿbⁿ terpenuhi ✓", fg=GREEN)
            self._log_write("═══ ACCEPTED — String adalah anggota bahasa aⁿbⁿ ═══\n", "accepted")
        else:
            self._update_result("✗\nREJECTED", RED)
            self._result_sub.config(text="String ditolak!\nBukan anggota aⁿbⁿ ✗", fg=RED)
            self._log_write("═══ REJECTED — String bukan anggota bahasa aⁿbⁿ ═══\n", "rejected")

    def _toggle_auto(self):
        if self._auto_job is not None:
            self._stop_auto()
            self._btn_auto.config(text="⚡ Auto", bg=ACCENT2)
        else:
            if not self._steps:
                self._start_simulation()
            self._btn_auto.config(text="⏸ Pause", bg=ORANGE)
            self._run_auto()

    def _run_auto(self):
        if self._current_step >= len(self._steps) - 1:
            self._stop_auto()
            self._show_final()
            return
        self._step_forward()
        delay = int(1200 / self._speed_var.get())
        self._auto_job = self.after(delay, self._run_auto)

    def _stop_auto(self):
        if self._auto_job is not None:
            self.after_cancel(self._auto_job)
            self._auto_job = None
        self._btn_auto.config(text="⚡ Auto", bg=ACCENT2)

    def _reset(self):
        self._stop_auto()
        self._steps = []
        self._current_step = -1
        self._final_result = None
        self._active_state = None
        self._draw_state_diagram()
        self._draw_stack([BOTTOM])
        self._update_tape("", -1)
        self._update_state_label("—")
        self._update_result("—", GRAY)
        self._result_sub.config(text="Masukkan string\ndan tekan ▶ Step", fg=GRAY)
        self._step_label.config(text="Step: 0 / 0")
        self._clear_log()

    def _load_preset(self, val):
        self._reset()
        self._input_var.set(val)

    # ─────────────────────────────────────────
    #  VISUAL HELPERS
    # ─────────────────────────────────────────

    def _update_tape(self, s, head_pos):
        c = self._tape_canvas
        c.delete("all")
        if not s:
            c.create_text(10, 32, text="Input tape kosong", fill=GRAY,
                          font=FONT_SMALL, anchor="w")
            return

        cell_w = 42
        cell_h = 42
        start_x = 10
        y = 11

        for i, ch in enumerate(s):
            x = start_x + i * cell_w
            is_current = (i == head_pos)
            is_read = (i < head_pos)

            if is_current:
                bg = ACCENT
                outline = WHITE
                fg = WHITE
                lw = 2
            elif is_read:
                bg = BG_INPUT
                outline = GRAY
                fg = GRAY
                lw = 1
            else:
                bg = BG_CARD
                outline = GRAY
                fg = WHITE
                lw = 1

            c.create_rectangle(x, y, x + cell_w - 3, y + cell_h - 3,
                               fill=bg, outline=outline, width=lw)
            c.create_text(x + (cell_w - 3) // 2, y + (cell_h - 3) // 2,
                         text=ch, fill=fg, font=FONT_MONO)

            # Index below
            c.create_text(x + (cell_w - 3) // 2, y + cell_h + 2,
                         text=str(i), fill=GRAY, font=("Consolas", 8))

        # Head pointer
        if 0 <= head_pos < len(s):
            hx = start_x + head_pos * cell_w + (cell_w - 3) // 2
            c.create_text(hx, y + cell_h + 14, text="▲", fill=ACCENT,
                         font=("Segoe UI", 10, "bold"))

    def _update_state_label(self, state):
        colors = {
            "START":    (ACCENT,  WHITE),
            "READ_A":   (YELLOW,  BG_DARK),
            "READ_B":   (ORANGE,  BG_DARK),
            "ACCEPTED": (GREEN,   BG_DARK),
            "REJECTED": (RED,     WHITE),
            "—":        (BG_CARD, GRAY),
        }
        bg, fg = colors.get(state, (BG_CARD, GRAY))
        self._state_label.config(text=state, bg=bg, fg=fg)

    def _update_result(self, text, color):
        self._result_label.config(text=text, fg=color)

    def _clear_log(self):
        self._log_text.config(state="normal")
        self._log_text.delete("1.0", "end")
        self._log_text.config(state="disabled")

    def _log_write(self, text, tag="step"):
        self._log_text.config(state="normal")
        self._log_text.insert("end", text, tag)
        self._log_text.see("end")
        self._log_text.config(state="disabled")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    app = PDASimulator()

    # Center window
    app.update_idletasks()
    w, h = 1050, 720
    sw = app.winfo_screenwidth()
    sh = app.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    app.geometry(f"{w}x{h}+{x}+{y}")

    app.mainloop()
