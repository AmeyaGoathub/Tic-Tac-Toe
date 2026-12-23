import math
import random
import tkinter as tk

BG = "#140c1f"
PANEL = "#1f1230"
CARD = "#2a1940"
BORDER = "#4c2f6e"
TEXT = "#fff8e7"

COLOR_X = "#06d6a0"
COLOR_O = "#ff006e"
COLOR_WIN = "#ffb703"
COLOR_LOSE = "#ff2a5f"
COLOR_DRAW = "#b5838d"
COLOR_ACCENT = "#fb8500"

WIN_LINES = [
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
]


class TicTacToeSolar:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic Tac Toe - Solar Arcade")
        self.root.geometry("720x770")
        self.root.minsize(640, 700)
        self.root.configure(bg=BG)

        self.board = [" "] * 9
        self.current_player = "X"
        self.game_mode = "AI"
        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self.game_over = False
        self.ai_thinking = False
        self.hover_cell = -1
        self.win_combo = None

        self.cell_size = 118
        self.gap = 12
        self.pad = 18
        self.board_px = self.cell_size * 3 + self.gap * 2 + self.pad * 2

        self.tick = 0
        self.particles = []
        self.embers = []
        self.ripples = []
        self.anim_jobs = []
        self.shake_offset = (0, 0)
        self.banner_active = False
        self.banner_word = ""
        self.banner_color = COLOR_WIN
        self.banner_sub = ""
        self.banner_scale = 0.0

        self.build_ui()
        self.init_embers()
        self.draw_board()
        self.update_mode_buttons()
        self.update_score()
        self.ambient_loop()

    def build_ui(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", pady=(14, 2))

        self.title_canvas = tk.Canvas(
            header, width=420, height=62, bg=BG, highlightthickness=0
        )
        self.title_canvas.pack()

        self.title_text_id = self.title_canvas.create_text(
            210,
            26,
            text="TIC TAC TOE",
            font=("Segoe UI", 27, "bold"),
            fill=TEXT,
        )
        self.title_canvas.create_line(
            60, 50, 360, 50, fill=BORDER, width=3, capstyle=tk.ROUND
        )
        self.shimmer_id = self.title_canvas.create_line(
            60, 50, 120, 50, fill=COLOR_WIN, width=4, capstyle=tk.ROUND
        )

        self.status_lbl = tk.Label(
            header,
            text="Your Turn (X) • Play vs Solar AI",
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_X,
            bg=BG,
        )
        self.status_lbl.pack(pady=(2, 8))

        self.board_wrap = tk.Frame(
            self.root,
            bg=PANEL,
            highlightbackground=COLOR_ACCENT,
            highlightthickness=2,
            padx=10,
            pady=10,
        )
        self.board_wrap.pack(pady=4)

        self.canvas = tk.Canvas(
            self.board_wrap,
            width=self.board_px,
            height=self.board_px,
            bg=PANEL,
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<Motion>", self.on_canvas_hover)
        self.canvas.bind("<Leave>", self.on_canvas_leave)

        score_frame = tk.Frame(
            self.root,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=2,
            padx=18,
            pady=10,
        )
        score_frame.pack(pady=(16, 10), ipadx=10)

        self.score_x_lbl = tk.Label(
            score_frame,
            text="X WINS: 0",
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_X,
            bg=CARD,
            width=12,
        )
        self.score_x_lbl.grid(row=0, column=0, padx=8)

        self.score_d_lbl = tk.Label(
            score_frame,
            text="DRAWS: 0",
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_WIN,
            bg=CARD,
            width=12,
        )
        self.score_d_lbl.grid(row=0, column=1, padx=8)

        self.score_o_lbl = tk.Label(
            score_frame,
            text="O WINS: 0",
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_O,
            bg=CARD,
            width=12,
        )
        self.score_o_lbl.grid(row=0, column=2, padx=8)

        controls = tk.Frame(self.root, bg=BG)
        controls.pack(pady=(6, 12))

        self.ai_btn = tk.Button(
            controls,
            text="PLAY VS AI",
            command=lambda: self.set_mode("AI"),
            font=("Segoe UI", 10, "bold"),
            bg=PANEL,
            fg=COLOR_X,
            activebackground="#048a67",
            activeforeground=TEXT,
            relief="flat",
            padx=18,
            pady=9,
            cursor="hand2",
            highlightbackground=COLOR_X,
            highlightthickness=2,
        )
        self.ai_btn.grid(row=0, column=0, padx=8)

        self.two_btn = tk.Button(
            controls,
            text="TWO PLAYER",
            command=lambda: self.set_mode("TWO"),
            font=("Segoe UI", 10, "bold"),
            bg=PANEL,
            fg=COLOR_WIN,
            activebackground="#b88200",
            activeforeground=TEXT,
            relief="flat",
            padx=18,
            pady=9,
            cursor="hand2",
            highlightbackground=COLOR_WIN,
            highlightthickness=2,
        )
        self.two_btn.grid(row=0, column=1, padx=8)

        self.restart_btn = tk.Button(
            controls,
            text="RESTART",
            command=self.restart_game,
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_O,
            fg=TEXT,
            activebackground="#c90056",
            activeforeground=TEXT,
            relief="flat",
            padx=20,
            pady=9,
            cursor="hand2",
            highlightbackground="#ff5c9e",
            highlightthickness=2,
        )
        self.restart_btn.grid(row=0, column=2, padx=8)
        self.restart_btn.bind(
            "<Enter>",
            lambda e: self.restart_btn.config(
                bg="#d9005e", highlightbackground="#ff99c2"
            ),
        )
        self.restart_btn.bind(
            "<Leave>",
            lambda e: self.restart_btn.config(
                bg=COLOR_O, highlightbackground="#ff5c9e"
            ),
        )

    def init_embers(self):
        for _ in range(18):
            x = random.uniform(6, self.board_px - 6)
            y = random.uniform(6, self.board_px - 6)
            r = random.uniform(1.5, 3.0)
            color = random.choice([COLOR_WIN, COLOR_ACCENT, COLOR_O, COLOR_X])
            eid = self.canvas.create_oval(
                x - r, y - r, x + r, y + r, fill=color, outline="", tags="ember"
            )
            self.embers.append(
                {
                    "id": eid,
                    "x": x,
                    "y": y,
                    "r": r,
                    "vy": random.uniform(-0.8, -0.25),
                    "vx": random.uniform(-0.25, 0.25),
                }
            )
        self.canvas.tag_lower("ember")

    def ambient_loop(self):
        self.tick += 1
        t = self.tick

        shimmer_x = 60 + ((t * 5) % 240)
        self.title_canvas.coords(self.shimmer_id, shimmer_x, 50, shimmer_x + 60, 50)
        title_colors = [TEXT, "#ffe599", COLOR_WIN, "#ffe599"]
        self.title_canvas.itemconfig(
            self.title_text_id, fill=title_colors[(t // 12) % len(title_colors)]
        )

        for e in self.embers:
            e["x"] += e["vx"]
            e["y"] += e["vy"]
            if e["y"] < -4:
                e["y"] = self.board_px + 4
                e["x"] = random.uniform(8, self.board_px - 8)
            r = e["r"]
            self.canvas.coords(e["id"], e["x"] - r, e["y"] - r, e["x"] + r, e["y"] + r)

        if self.win_combo:
            pulse = COLOR_WIN if (t // 6) % 2 == 0 else COLOR_ACCENT
            self.board_wrap.config(highlightbackground=pulse)

        if self.banner_active:
            self.draw_banner()

        self.step_ripples()
        self.step_particles()
        self.root.after(40, self.ambient_loop)

    def show_banner(self, word, sub, color):
        self.banner_active = True
        self.banner_word = word
        self.banner_sub = sub
        self.banner_color = color
        self.banner_scale = 0.25
        self.draw_banner()

    def draw_banner(self):
        self.canvas.delete("banner")
        cx, cy = self.board_px / 2, self.board_px / 2

        if self.banner_scale < 1.0:
            self.banner_scale = min(1.0, self.banner_scale + 0.12)

        pulse = 1.0 + math.sin(self.tick * 0.22) * 0.06
        scale = self.banner_scale * pulse

        w = 158 * self.banner_scale
        h = 64 * self.banner_scale

        self.canvas.create_rectangle(
            cx - w,
            cy - h,
            cx + w,
            cy + h,
            fill="#140c1f",
            outline=self.banner_color,
            width=4,
            tags="banner",
        )
        self.canvas.create_rectangle(
            cx - w + 6,
            cy - h + 6,
            cx + w - 6,
            cy + h - 6,
            fill="",
            outline=TEXT,
            width=1,
            tags="banner",
        )

        font_size = max(12, int(36 * scale))
        self.canvas.create_text(
            cx + 3,
            cy - 12 + 3,
            text=self.banner_word,
            font=("Segoe UI", font_size, "bold"),
            fill="#000000",
            tags="banner",
        )
        self.canvas.create_text(
            cx,
            cy - 12,
            text=self.banner_word,
            font=("Segoe UI", font_size, "bold"),
            fill=self.banner_color,
            tags="banner",
        )
        if self.banner_scale > 0.7:
            self.canvas.create_text(
                cx,
                cy + 30,
                text=self.banner_sub,
                font=("Segoe UI", 11, "bold"),
                fill=TEXT,
                tags="banner",
            )

    def cell_bounds(self, idx):
        r, c = divmod(idx, 3)
        ox, oy = self.shake_offset
        x1 = self.pad + c * (self.cell_size + self.gap) + ox
        y1 = self.pad + r * (self.cell_size + self.gap) + oy
        return x1, y1, x1 + self.cell_size, y1 + self.cell_size

    def cell_from_xy(self, x, y):
        for i in range(9):
            x1, y1, x2, y2 = self.cell_bounds(i)
            if x1 <= x <= x2 and y1 <= y <= y2:
                return i
        return -1

    def draw_board(self):
        self.canvas.delete("board")
        self.canvas.delete("brackets")

        for i in range(9):
            x1, y1, x2, y2 = self.cell_bounds(i)
            is_win = self.win_combo and i in self.win_combo
            is_hover = (
                i == self.hover_cell
                and self.board[i] == " "
                and not self.game_over
                and not self.ai_thinking
            )
            if is_win:
                fill = "#3d2618"
                outline = COLOR_WIN
                width = 3
            elif is_hover:
                fill = "#372154"
                outline = COLOR_X if self.current_player == "X" else COLOR_O
                width = 2
            else:
                fill = CARD
                outline = BORDER
                width = 2

            self.canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                fill=fill,
                outline=outline,
                width=width,
                tags="board",
            )

            if is_hover:
                b = 14
                c = COLOR_X if self.current_player == "X" else COLOR_O
                for px, py, dx, dy in [
                    (x1 + 6, y1 + 6, b, b),
                    (x2 - 6, y1 + 6, -b, b),
                    (x1 + 6, y2 - 6, b, -b),
                    (x2 - 6, y2 - 6, -b, -b),
                ]:
                    self.canvas.create_line(
                        px, py, px + dx, py, fill=c, width=3, tags="brackets"
                    )
                    self.canvas.create_line(
                        px, py, px, py + dy, fill=c, width=3, tags="brackets"
                    )

        self.canvas.tag_lower("board")
        self.canvas.tag_lower("ember")

    def spawn_ripple(self, cx, cy, color):
        rid = self.canvas.create_oval(
            cx - 10, cy - 10, cx + 10, cy + 10, outline=color, width=4, tags="ripple"
        )
        self.ripples.append(
            {"id": rid, "cx": cx, "cy": cy, "r": 10, "max_r": 70, "color": color}
        )

    def step_ripples(self):
        alive = []
        for rp in self.ripples:
            rp["r"] += 4.5
            if rp["r"] < rp["max_r"]:
                cx, cy, r = rp["cx"], rp["cy"], rp["r"]
                w = max(1, int(4 * (1 - r / rp["max_r"])))
                self.canvas.coords(rp["id"], cx - r, cy - r, cx + r, cy + r)
                self.canvas.itemconfig(rp["id"], width=w)
                alive.append(rp)
            else:
                self.canvas.delete(rp["id"])
        self.ripples = alive

    def spawn_sparks(self, cx, cy, colors, count=14, speed_range=(2.0, 5.5)):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(*speed_range)
            size = random.uniform(2, 4.5)
            color = random.choice(colors)
            pid = self.canvas.create_oval(
                cx - size,
                cy - size,
                cx + size,
                cy + size,
                fill=color,
                outline="",
                tags="sparks",
            )
            self.particles.append(
                {
                    "id": pid,
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed - 0.8,
                    "life": random.randint(18, 34),
                }
            )

    def step_particles(self):
        alive = []
        for p in self.particles:
            if p["life"] > 0:
                self.canvas.move(p["id"], p["vx"], p["vy"])
                p["vy"] += 0.22
                p["life"] -= 1
                alive.append(p)
            else:
                self.canvas.delete(p["id"])
        self.particles = alive

    def animate_mark(self, idx, player, step=1, total_steps=10):
        x1, y1, x2, y2 = self.cell_bounds(idx)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        m = 28
        tag = f"mark_{idx}"
        self.canvas.delete(tag)

        progress = step / total_steps
        eased = 1 - (1 - progress) ** 3

        if player == "X":
            span = (x2 - x1 - 2 * m) * eased
            self.canvas.create_line(
                x1 + m,
                y1 + m,
                x1 + m + span,
                y1 + m + span,
                fill=COLOR_X,
                width=11,
                capstyle=tk.ROUND,
                tags=(tag, "marks"),
            )
            self.canvas.create_line(
                x2 - m,
                y1 + m,
                x2 - m - span,
                y1 + m + span,
                fill=COLOR_X,
                width=11,
                capstyle=tk.ROUND,
                tags=(tag, "marks"),
            )
            if step == total_steps:
                self.spawn_sparks(
                    cx, cy, [COLOR_X, "#a7f3d0", TEXT], count=10, speed_range=(1.8, 4.2)
                )
        else:
            r = ((self.cell_size / 2) - m) * (0.4 + 0.6 * eased)
            self.canvas.create_oval(
                cx - r,
                cy - r,
                cx + r,
                cy + r,
                outline=COLOR_O,
                width=11,
                tags=(tag, "marks"),
            )
            if step == total_steps:
                self.spawn_ripple(cx, cy, COLOR_O)

        if step < total_steps:
            job = self.root.after(16, self.animate_mark, idx, player, step + 1, total_steps)
            self.anim_jobs.append(job)

    def animate_win_line(self, combo, step=1, total_steps=14):
        a, _, c = combo
        ax1, ay1, ax2, ay2 = self.cell_bounds(a)
        cx1, cy1, cx2, cy2 = self.cell_bounds(c)
        sx, sy = (ax1 + ax2) / 2, (ay1 + ay2) / 2
        ex, ey = (cx1 + cx2) / 2, (cy1 + cy2) / 2

        progress = step / total_steps
        eased = 1 - (1 - progress) ** 3
        nx = sx + (ex - sx) * eased
        ny = sy + (ey - sy) * eased

        self.canvas.delete("winline")
        self.canvas.create_line(
            sx, sy, nx, ny, fill=COLOR_ACCENT, width=14, capstyle=tk.ROUND, tags="winline"
        )
        self.canvas.create_line(
            sx, sy, nx, ny, fill=COLOR_WIN, width=7, capstyle=tk.ROUND, tags="winline"
        )

        if step % 3 == 0:
            self.spawn_sparks(
                nx,
                ny,
                [COLOR_WIN, COLOR_ACCENT, COLOR_O, COLOR_X, TEXT],
                count=8,
                speed_range=(2.0, 5.0),
            )

        if step < total_steps:
            job = self.root.after(18, self.animate_win_line, combo, step + 1, total_steps)
            self.anim_jobs.append(job)

    def screen_shake(self, count=8):
        if count <= 0:
            self.shake_offset = (0, 0)
            self.draw_board()
            return
        dx = random.randint(-5, 5)
        dy = random.randint(-4, 4)
        self.shake_offset = (dx, dy)
        self.draw_board()
        job = self.root.after(28, self.screen_shake, count - 1)
        self.anim_jobs.append(job)

    def check_winner(self):
        for a, b, c in WIN_LINES:
            if self.board[a] == self.board[b] == self.board[c] != " ":
                return self.board[a], (a, b, c)
        if " " not in self.board:
            return "Draw", None
        return None, None

    def minimax(self, depth, is_max, alpha, beta):
        result, _ = self.check_winner()
        if result == "O":
            return 10 - depth
        if result == "X":
            return depth - 10
        if result == "Draw":
            return 0

        if is_max:
            best = -math.inf
            for i in range(9):
                if self.board[i] == " ":
                    self.board[i] = "O"
                    score = self.minimax(depth + 1, False, alpha, beta)
                    self.board[i] = " "
                    best = max(best, score)
                    alpha = max(alpha, best)
                    if beta <= alpha:
                        break
            return best
        else:
            best = math.inf
            for i in range(9):
                if self.board[i] == " ":
                    self.board[i] = "X"
                    score = self.minimax(depth + 1, True, alpha, beta)
                    self.board[i] = " "
                    best = min(best, score)
                    beta = min(beta, best)
                    if beta <= alpha:
                        break
            return best

    def best_move(self):
        best_score = -math.inf
        move = -1
        for i in range(9):
            if self.board[i] == " ":
                self.board[i] = "O"
                score = self.minimax(0, False, -math.inf, math.inf)
                self.board[i] = " "
                if score > best_score:
                    best_score = score
                    move = i
        return move

    def on_canvas_hover(self, event):
        idx = self.cell_from_xy(event.x, event.y)
        if idx != self.hover_cell:
            self.hover_cell = idx
            self.draw_board()

    def on_canvas_leave(self, _event):
        if self.hover_cell != -1:
            self.hover_cell = -1
            self.draw_board()

    def on_canvas_click(self, event):
        if self.game_over or self.ai_thinking:
            return
        idx = self.cell_from_xy(event.x, event.y)
        if idx == -1 or self.board[idx] != " ":
            return

        self.board[idx] = self.current_player
        self.animate_mark(idx, self.current_player)
        self.draw_board()

        result, combo = self.check_winner()
        if result:
            self.end_game(result, combo)
            return

        if self.game_mode == "AI" and self.current_player == "X":
            self.current_player = "O"
            self.ai_thinking = True
            self.status_lbl.config(text="Solar AI is thinking (O)...", fg=COLOR_O)
            job = self.root.after(300, self.ai_turn)
            self.anim_jobs.append(job)
        else:
            self.current_player = "O" if self.current_player == "X" else "X"
            clr = COLOR_X if self.current_player == "X" else COLOR_O
            self.status_lbl.config(text=f"Player {self.current_player}'s Turn", fg=clr)

    def ai_turn(self):
        if self.game_over:
            self.ai_thinking = False
            return
        move = self.best_move()
        if move != -1:
            self.board[move] = "O"
            self.animate_mark(move, "O")
        self.ai_thinking = False
        self.draw_board()

        result, combo = self.check_winner()
        if result:
            self.end_game(result, combo)
        else:
            self.current_player = "X"
            self.status_lbl.config(text="Your Turn (X)", fg=COLOR_X)

    def end_game(self, result, combo):
        self.game_over = True
        self.win_combo = combo
        self.draw_board()
        cx, cy = self.board_px / 2, self.board_px / 2

        if result == "Draw":
            self.scores["Draw"] += 1
            self.status_lbl.config(
                text="DRAW! Nobody wins • Click Restart", fg=COLOR_WIN
            )
            for i in range(9):
                x1, y1, x2, y2 = self.cell_bounds(i)
                self.spawn_ripple((x1 + x2) / 2, (y1 + y2) / 2, COLOR_WIN)
            job = self.root.after(
                180, lambda: self.show_banner("DRAW!", "EQUAL MATCH", COLOR_WIN)
            )
            self.anim_jobs.append(job)
        else:
            self.scores[result] += 1
            self.screen_shake(8)
            if combo:
                self.animate_win_line(combo)

            if self.game_mode == "AI":
                if result == "X":
                    word, sub, clr = "WIN!", "YOU BEAT THE AI", COLOR_X
                    sparks = [COLOR_X, COLOR_WIN, TEXT]
                else:
                    word, sub, clr = "LOSE!", "SOLAR AI WINS", COLOR_LOSE
                    sparks = [COLOR_LOSE, COLOR_O, COLOR_ACCENT]
            else:
                clr = COLOR_X if result == "X" else COLOR_O
                word, sub = f"{result} WINS!", "VICTORY"
                sparks = [clr, COLOR_WIN, TEXT]

            self.status_lbl.config(
                text=f"{word} • {sub}", fg=clr
            )
            self.spawn_sparks(cx, cy, sparks, count=36, speed_range=(2.5, 7.0))
            self.spawn_ripple(cx, cy, clr)
            job = self.root.after(
                220, lambda: self.show_banner(word, sub, clr)
            )
            self.anim_jobs.append(job)

        self.update_score()

    def update_score(self):
        self.score_x_lbl.config(text=f"X WINS: {self.scores['X']}")
        self.score_d_lbl.config(text=f"DRAWS: {self.scores['Draw']}")
        self.score_o_lbl.config(text=f"O WINS: {self.scores['O']}")

    def update_mode_buttons(self):
        if self.game_mode == "AI":
            self.ai_btn.config(bg="#048a67", fg=TEXT)
            self.two_btn.config(bg=PANEL, fg=COLOR_WIN)
        else:
            self.two_btn.config(bg="#b88200", fg=TEXT)
            self.ai_btn.config(bg=PANEL, fg=COLOR_X)

    def set_mode(self, mode):
        self.game_mode = mode
        self.update_mode_buttons()
        self.restart_game()

    def restart_game(self):
        for job in self.anim_jobs:
            try:
                self.root.after_cancel(job)
            except tk.TclError:
                pass
        self.anim_jobs.clear()

        self.board = [" "] * 9
        self.current_player = "X"
        self.game_over = False
        self.ai_thinking = False
        self.win_combo = None
        self.hover_cell = -1
        self.shake_offset = (0, 0)
        self.banner_active = False
        self.board_wrap.config(highlightbackground=COLOR_ACCENT)

        for rp in self.ripples:
            self.canvas.delete(rp["id"])
        self.ripples.clear()
        for p in self.particles:
            self.canvas.delete(p["id"])
        self.particles.clear()

        self.canvas.delete("marks")
        self.canvas.delete("winline")
        self.canvas.delete("banner")
        self.draw_board()

        mode_txt = "Play vs Solar AI" if self.game_mode == "AI" else "Two Player Mode"
        self.status_lbl.config(text=f"Your Turn (X) • {mode_txt}", fg=COLOR_X)


if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeSolar(root)
    root.mainloop()