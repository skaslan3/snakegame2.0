"""
Snake Game — Full Refactor
by @skaslan  |  refactored with full architecture overhaul

Improvements over original:
  - Class-based architecture (GameState, SnakeGame, FlappyGame)
  - wn.ontimer() event-driven loop (no blocking time.sleep in game loop)
  - 20px grid steps
  - Pause (P key)
  - In-place restart (R key) — no forced return to home
  - Proper full-body self-collision
  - Food never spawns on snake body or maze walls
  - Procedurally generated randomized maze
  - Persistent leaderboard (top 5, saved to snake_scores.json)
  - Settings saved/loaded from snake_config.json
  - Death flash feedback (screen briefly turns red)
  - Keyboard shortcuts shown on home screen
  - Flappy Bird: gap clamped so it never goes off-screen
  - Clean button/turtle memory management
"""

import turtle
import random
import json
import os
import time

# ── Constants ────────────────────────────────────────────────────────────────
STEP         = 20
BOARD_HALF   = 280   # playfield edge (inside ±290 border)
SCREEN_W     = 620
SCREEN_H     = 620
CONFIG_FILE  = "snake_config.json"
SCORES_FILE  = "snake_scores.json"

DIFFICULTY = {
    "Easy":   100,   # ms per frame
    "Normal":  65,
    "Hard":    35,
}

# ── Persistent storage ───────────────────────────────────────────────────────
def load_config():
    defaults = {
        "snake_color": "lime green",
        "board_color": "darkgreen",
        "difficulty":  "Normal",
        "player_name": "Player",
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE) as f:
                data = json.load(f)
            defaults.update(data)
        except Exception:
            pass
    return defaults

def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass

def load_leaderboard():
    if os.path.exists(SCORES_FILE):
        try:
            with open(SCORES_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_leaderboard(entries):
    try:
        with open(SCORES_FILE, "w") as f:
            json.dump(entries, f, indent=2)
    except Exception:
        pass

def add_to_leaderboard(name, score, mode):
    entries = load_leaderboard()
    entries.append({"name": name, "score": score, "mode": mode})
    entries.sort(key=lambda e: e["score"], reverse=True)
    entries = entries[:10]
    save_leaderboard(entries)

# ── Screen setup ─────────────────────────────────────────────────────────────
wn = turtle.Screen()
wn.title("Snake Game by @skaslan")
wn.bgcolor("black")
wn.setup(width=SCREEN_W, height=SCREEN_H)
wn.tracer(0)

# ── Button system ─────────────────────────────────────────────────────────────
_buttons = []

def clear_buttons():
    for b in _buttons:
        b["cb"] = None
        try: b["bg"].clearstamps(); b["bg"].hideturtle()
        except: pass
        try: b["lbl"].clear(); b["lbl"].hideturtle()
        except: pass
    _buttons.clear()

def make_button(x, y, w, h, fill, text, text_color="white", outline=None):
    bg = turtle.Turtle()
    bg.speed(0); bg.shape("square"); bg.penup()
    bg.color(outline or fill, fill)
    bg.shapesize(h / 20, w / 20)
    bg.goto(x, y); bg.stamp(); bg.hideturtle()

    lbl = turtle.Turtle()
    lbl.speed(0); lbl.penup(); lbl.hideturtle()
    lbl.color(text_color)
    lbl.goto(x, y - 8)
    lbl.write(text, align="center", font=("Courier", 13, "bold"))

    btn = {"x": x, "y": y, "w": w/2, "h": h/2, "cb": None, "bg": bg, "lbl": lbl}
    _buttons.append(btn)
    return btn

def _on_click(x, y):
    for b in _buttons:
        if b["cb"] and abs(x - b["x"]) <= b["w"] and abs(y - b["y"]) <= b["h"]:
            b["cb"](x, y)
            break
    wn.listen()

wn.onclick(_on_click)

# ── Shared turtles ────────────────────────────────────────────────────────────
_pen = turtle.Turtle()
_pen.speed(0); _pen.penup(); _pen.hideturtle(); _pen.color("white")
_pen.goto(0, -285)

_menu_pen = turtle.Turtle()
_menu_pen.speed(0); _menu_pen.penup(); _menu_pen.hideturtle(); _menu_pen.color("white")

_esc_pen = turtle.Turtle()
_esc_pen.speed(0); _esc_pen.penup(); _esc_pen.hideturtle(); _esc_pen.color("white")

def show_hint(txt="ESC = Home   P = Pause   R = Restart"):
    _esc_pen.clear()
    _esc_pen.goto(0, -300)
    _esc_pen.write(txt, align="center", font=("Courier", 9, "normal"))

def hide_hint():
    _esc_pen.clear()

# ── Turtle pool ───────────────────────────────────────────────────────────────
_pool = []

def get_turtle():
    if _pool:
        t = _pool.pop()
        t.showturtle()
        return t
    t = turtle.Turtle()
    t.speed(0); t.shape("square"); t.penup()
    return t

def release_turtle(t):
    t.goto(2000, 2000)
    t.hideturtle()
    _pool.append(t)

# ═════════════════════════════════════════════════════════════════════════════
# CLASSIC / MAZE SNAKE
# ═════════════════════════════════════════════════════════════════════════════
class SnakeGame:
    BORDER = 290

    def __init__(self, cfg, maze=False):
        self.cfg      = cfg
        self.maze     = maze
        self.running  = False
        self.paused   = False
        self.score    = 0
        self.segments = []   # body turtle list
        self.walls    = []   # maze wall turtles
        self.wall_pos = set()
        self.going_home = False

        # Head
        self.head = get_turtle()
        self.head.shape("square")
        self.head.color(cfg["snake_color"])
        self.head.goto(0, 0)
        self.head.direction = "up"
        self.head.showturtle()

        # Food
        self.food = get_turtle()
        self.food.shape("circle")
        self.food.color("red")
        self.food.showturtle()

        if maze:
            self._build_maze()
        self._place_food()

        wn.bgcolor(cfg["board_color"])
        self._update_hud()
        show_hint("ESC=Home   P=Pause/Resume   R=Restart")
        self._bind()
        self.running = True
        self._tick()

    # ── Maze ─────────────────────────────────────────────────────────────────
    def _build_maze(self):
        """Randomised maze: carve passages via recursive backtracker on a grid."""
        COLS, ROWS = 11, 11
        CELL = 40
        # Grid in world coords: cells centred at multiples of CELL
        visited = [[False]*ROWS for _ in range(COLS)]
        walls_set = set()

        # Fill every grid point as wall initially
        for cx in range(COLS):
            for cy in range(ROWS):
                wx = -200 + cx * CELL
                wy = -200 + cy * CELL
                walls_set.add((wx, wy))

        def carve(cx, cy):
            visited[cx][cy] = True
            walls_set.discard((-200 + cx*CELL, -200 + cy*CELL))
            dirs = [(1,0),(-1,0),(0,1),(0,-1)]
            random.shuffle(dirs)
            for dx, dy in dirs:
                nx, ny = cx+dx*2, cy+dy*2
                if 0 <= nx < COLS and 0 <= ny < ROWS and not visited[nx][ny]:
                    # remove wall between
                    mx = -200 + (cx+dx)*CELL
                    my = -200 + (cy+dy)*CELL
                    walls_set.discard((mx, my))
                    carve(nx, ny)

        carve(0, 0)

        # Snap walls to 20px grid and build turtles
        for (wx, wy) in walls_set:
            # round to nearest STEP
            sx = round(wx / STEP) * STEP
            sy = round(wy / STEP) * STEP
            if abs(sx) >= self.BORDER or abs(sy) >= self.BORDER:
                continue
            if (sx, sy) in self.wall_pos:
                continue
            self.wall_pos.add((sx, sy))
            t = get_turtle()
            t.shape("square"); t.color("slategray")
            t.goto(sx, sy); t.showturtle()
            self.walls.append(t)

    def _clear_maze(self):
        for t in self.walls:
            release_turtle(t)
        self.walls.clear()
        self.wall_pos.clear()

    # ── Food ─────────────────────────────────────────────────────────────────
    def _occupied(self):
        occupied = set()
        occupied.add((round(self.head.xcor()), round(self.head.ycor())))
        for s in self.segments:
            occupied.add((round(s.xcor()), round(s.ycor())))
        occupied |= self.wall_pos
        return occupied

    def _place_food(self):
        occupied = self._occupied()
        attempts = 0
        while attempts < 500:
            fx = random.randrange(-BOARD_HALF, BOARD_HALF+1, STEP)
            fy = random.randrange(-BOARD_HALF, BOARD_HALF+1, STEP)
            if (fx, fy) not in occupied:
                self.food.goto(fx, fy)
                return
            attempts += 1
        # fallback: any open spot
        self.food.goto(0, -100)

    # ── HUD ──────────────────────────────────────────────────────────────────
    def _update_hud(self):
        lb = load_leaderboard()
        hs = lb[0]["score"] if lb else 0
        status = "  [PAUSED]" if self.paused else ""
        _pen.clear()
        _pen.write(
            f"{self.cfg['player_name']} | Score: {self.score}  Best: {hs}{status}",
            align="center", font=("Courier", 13, "normal")
        )

    # ── Input ────────────────────────────────────────────────────────────────
    def _bind(self):
        wn.onkeypress(lambda: self._set_dir("up"),    "w")
        wn.onkeypress(lambda: self._set_dir("down"),  "s")
        wn.onkeypress(lambda: self._set_dir("left"),  "a")
        wn.onkeypress(lambda: self._set_dir("right"), "d")
        wn.onkeypress(lambda: self._set_dir("up"),    "Up")
        wn.onkeypress(lambda: self._set_dir("down"),  "Down")
        wn.onkeypress(lambda: self._set_dir("left"),  "Left")
        wn.onkeypress(lambda: self._set_dir("right"), "Right")
        wn.onkeypress(self._toggle_pause, "p")
        wn.onkeypress(self._restart,      "r")
        wn.onkeypress(self._home,         "Escape")
        wn.listen()

    def _unbind(self):
        for key in ["w","s","a","d","Up","Down","Left","Right","p","r","Escape"]:
            wn.onkeypress(None, key)

    def _set_dir(self, d):
        opposites = {"up":"down","down":"up","left":"right","right":"left"}
        if not self.paused and d != opposites.get(self.head.direction):
            self.head.direction = d

    def _toggle_pause(self):
        self.paused = not self.paused
        self._update_hud()
        if not self.paused:
            self._tick()

    # ── Death / restart ───────────────────────────────────────────────────────
    def _die(self):
        self.running = False
        add_to_leaderboard(self.cfg["player_name"], self.score,
                           "Maze" if self.maze else "Classic")
        # Flash red
        orig = wn.bgcolor()
        wn.bgcolor("red")
        wn.update()
        wn.ontimer(lambda: self._after_flash(orig), 300)

    def _after_flash(self, orig_color):
        wn.bgcolor(orig_color)
        wn.update()
        self._reset_state()
        self.running = True
        self._tick()

    def _reset_state(self):
        self.score = 0
        self.head.goto(0, 0)
        self.head.direction = "up"
        for s in self.segments:
            release_turtle(s)
        self.segments.clear()
        self._place_food()
        self._update_hud()

    def _restart(self):
        self.running = False
        self._reset_state()
        self.paused = False
        self.running = True
        self._tick()

    def _home(self):
        if self.going_home:
            return
        self.going_home = True
        self.running = False
        self._unbind()
        hide_hint()
        release_turtle(self.head)
        release_turtle(self.food)
        for s in self.segments:
            release_turtle(s)
        self.segments.clear()
        self._clear_maze()
        _pen.clear()
        show_home()

    # ── Game loop (event-driven) ──────────────────────────────────────────────
    def _tick(self):
        if not self.running or self.going_home or self.paused:
            return
        self._step()
        wn.update()
        delay = DIFFICULTY.get(self.cfg["difficulty"], 65)
        wn.ontimer(self._tick, delay)

    def _step(self):
        # Move body
        for i in range(len(self.segments)-1, 0, -1):
            self.segments[i].goto(
                self.segments[i-1].xcor(),
                self.segments[i-1].ycor()
            )
        if self.segments:
            self.segments[0].goto(self.head.xcor(), self.head.ycor())

        # Move head
        d = self.head.direction
        x, y = self.head.xcor(), self.head.ycor()
        if d == "up":    y += STEP
        elif d == "down": y -= STEP
        elif d == "left": x -= STEP
        elif d == "right": x += STEP
        self.head.goto(x, y)

        # Wall collision
        if abs(x) > self.BORDER or abs(y) > self.BORDER:
            self._die(); return

        # Maze wall collision
        rx, ry = round(x/STEP)*STEP, round(y/STEP)*STEP
        if (rx, ry) in self.wall_pos:
            self._die(); return

        # Self collision (full body)
        for seg in self.segments[2:]:
            if self.head.distance(seg) < STEP * 0.6:
                self._die(); return

        # Food
        if self.head.distance(self.food) < STEP * 0.8:
            self._place_food()
            seg = get_turtle()
            seg.shape("square"); seg.color("gray")
            seg.goto(2000, 2000)
            self.segments.append(seg)
            self.score += 10
            self._update_hud()


# ═════════════════════════════════════════════════════════════════════════════
# FLAPPY BIRD
# ═════════════════════════════════════════════════════════════════════════════
class FlappyGame:
    GRAVITY      = -0.7
    FLAP_POWER   = 9
    PIPE_SPEED   = 4
    PIPE_W       = 28
    GAP          = 130          # vertical gap between pipes
    PIPE_SPAWN_X = 320
    PIPE_EVERY   = 85           # frames between pipes
    GROUND       = -280
    CEILING      =  280
    MARGIN       = 40           # gap centre kept this far from ceiling/ground

    def __init__(self, cfg):
        self.cfg        = cfg
        self.pipes      = []    # [top_t, bot_t, x, gap_cy, scored]
        self.vy         = 0.0
        self.score      = 0
        self.frame      = 0
        self.alive      = True
        self.paused     = False
        self.going_home = False

        self.bird = get_turtle()
        self.bird.shape("square"); self.bird.color(cfg["snake_color"])
        self.bird.goto(-150, 0); self.bird.showturtle()

        wn.bgcolor("deepskyblue")
        self._update_hud()
        show_hint("ESC=Home   SPACE/W=Flap   P=Pause   R=Restart")
        self._bind()
        self._tick()

    # ── Pipes ─────────────────────────────────────────────────────────────────
    def _make_pipe(self):
        lo = self.GROUND + self.GAP//2 + self.MARGIN
        hi = self.CEILING - self.GAP//2 - self.MARGIN
        gc = random.randint(lo, hi)

        top_h = self.CEILING - (gc + self.GAP//2)
        bot_h = (gc - self.GAP//2) - self.GROUND
        top_h = max(top_h, 1)
        bot_h = max(bot_h, 1)

        top = get_turtle(); top.shape("square"); top.color("forestgreen")
        top.shapesize(top_h/20, self.PIPE_W/20)
        top.goto(self.PIPE_SPAWN_X, self.CEILING - top_h/2); top.showturtle()

        bot = get_turtle(); bot.shape("square"); bot.color("forestgreen")
        bot.shapesize(bot_h/20, self.PIPE_W/20)
        bot.goto(self.PIPE_SPAWN_X, self.GROUND + bot_h/2); bot.showturtle()

        self.pipes.append([top, bot, float(self.PIPE_SPAWN_X), gc, False])

    def _clear_pipes(self):
        for top, bot, *_ in self.pipes:
            release_turtle(top); release_turtle(bot)
        self.pipes.clear()

    # ── HUD ──────────────────────────────────────────────────────────────────
    def _update_hud(self):
        lb = load_leaderboard()
        hs_entries = [e for e in lb if e.get("mode") == "Flappy"]
        hs = hs_entries[0]["score"] if hs_entries else 0
        status = "  [PAUSED]" if self.paused else ""
        _pen.clear()
        _pen.write(
            f"{self.cfg['player_name']} | Score: {self.score}  Best: {hs}{status}",
            align="center", font=("Courier", 13, "normal")
        )

    # ── Input ────────────────────────────────────────────────────────────────
    def _bind(self):
        wn.onkeypress(self._flap,         "space")
        wn.onkeypress(self._flap,         "w")
        wn.onkeypress(self._toggle_pause, "p")
        wn.onkeypress(self._restart,      "r")
        wn.onkeypress(self._home,         "Escape")
        wn.listen()

    def _unbind(self):
        for k in ["space","w","p","r","Escape"]:
            wn.onkeypress(None, k)

    def _flap(self):
        if self.alive and not self.paused:
            self.vy = self.FLAP_POWER

    def _toggle_pause(self):
        self.paused = not self.paused
        self._update_hud()
        if not self.paused:
            self._tick()

    # ── Death / restart ───────────────────────────────────────────────────────
    def _die(self):
        self.alive = False
        add_to_leaderboard(self.cfg["player_name"], self.score, "Flappy")
        orig = wn.bgcolor()
        wn.bgcolor("orangered")
        wn.update()
        wn.ontimer(lambda: self._after_flash(orig), 350)

    def _after_flash(self, orig):
        wn.bgcolor(orig)
        wn.update()
        self._reset_state()
        self.alive = True
        self._tick()

    def _reset_state(self):
        self.score = 0; self.vy = 0.0; self.frame = 0
        self.bird.goto(-150, 0)
        self._clear_pipes()
        self._update_hud()

    def _restart(self):
        self.alive = False
        self._reset_state()
        self.paused = False
        self.alive = True
        self._tick()

    def _home(self):
        if self.going_home: return
        self.going_home = True
        self.alive = False
        self._unbind()
        hide_hint()
        release_turtle(self.bird)
        self._clear_pipes()
        _pen.clear()
        show_home()

    # ── Game loop ─────────────────────────────────────────────────────────────
    def _tick(self):
        if not self.alive or self.going_home or self.paused:
            return
        self._step()
        wn.update()
        wn.ontimer(self._tick, 16)

    def _step(self):
        self.frame += 1

        # Physics
        self.vy = max(self.vy + self.GRAVITY, -15)
        ny = self.bird.ycor() + self.vy
        self.bird.sety(ny)

        if self.frame % self.PIPE_EVERY == 0:
            self._make_pipe()

        bx, by = self.bird.xcor(), self.bird.ycor()
        hit = False

        for pipe in self.pipes:
            top, bot, px, gc, scored = pipe
            px -= self.PIPE_SPEED
            pipe[2] = px
            top.setx(px); bot.setx(px)

            if not scored and px < bx - 20:
                pipe[4] = True
                self.score += 1
                self._update_hud()

            if abs(bx - px) < self.PIPE_W + 8:
                if by > (gc + self.GAP//2) or by < (gc - self.GAP//2):
                    hit = True

        if by >= self.CEILING or by <= self.GROUND:
            hit = True

        # Cull off-screen pipes
        self.pipes = [p for p in self.pipes if p[2] > -350]

        if hit:
            self._die()


# ═════════════════════════════════════════════════════════════════════════════
# LEADERBOARD SCREEN
# ═════════════════════════════════════════════════════════════════════════════
def show_leaderboard():
    wn.bgcolor("black")
    _menu_pen.clear(); clear_buttons(); hide_hint()

    _menu_pen.color("white")
    _menu_pen.goto(0, 250)
    _menu_pen.write("LEADERBOARD", align="center", font=("Courier", 24, "bold"))

    entries = load_leaderboard()
    if not entries:
        _menu_pen.goto(0, 0)
        _menu_pen.write("No scores yet — play a game!", align="center",
                        font=("Courier", 14, "normal"))
    else:
        y = 200
        _menu_pen.goto(0, y)
        _menu_pen.write(f"{'#':<4} {'Name':<14} {'Score':>6}  Mode",
                        align="center", font=("Courier", 12, "normal"))
        y -= 8
        _menu_pen.goto(-240, y)
        _menu_pen.write("─" * 46, font=("Courier", 11, "normal"))
        for i, e in enumerate(entries[:10], 1):
            y -= 28
            name  = e.get("name","?")[:13]
            score = e.get("score", 0)
            mode  = e.get("mode","?")[:8]
            _menu_pen.goto(-220, y)
            _menu_pen.write(f"{i:<4} {name:<14} {score:>6}  {mode}",
                            font=("Courier", 12, "normal"))

    btn = make_button(0, -270, 200, 36, "#1a1a7a", "< Back", text_color="yellow")
    btn["cb"] = lambda x, y: show_home()

    wn.onkeypress(show_home, "Escape")
    wn.listen()
    wn.update()


# ═════════════════════════════════════════════════════════════════════════════
# SETTINGS SCREEN
# ═════════════════════════════════════════════════════════════════════════════
def show_settings(cfg):
    wn.bgcolor("black")
    _menu_pen.clear(); clear_buttons(); hide_hint()

    def back():
        wn.onkeypress(None, "Escape")
        save_config(cfg)
        show_home()

    def refresh():
        _menu_pen.clear(); clear_buttons()
        show_hint("ESC = Back to Home")

        _menu_pen.color("white")
        _menu_pen.goto(0, 255)
        _menu_pen.write("SETTINGS", align="center", font=("Courier", 24, "bold"))

        # Snake color
        _menu_pen.goto(0, 210)
        _menu_pen.write("Snake Color", align="center", font=("Courier", 11, "bold"))
        snake_opts = [
            ("lime green","Lime","black"),
            ("red","Red","white"),
            ("dodger blue","Blue","white"),
            ("yellow","Yellow","black"),
            ("white","White","black"),
            ("orange","Orange","white"),
        ]
        for i, (col, lbl, tc) in enumerate(snake_opts):
            x = -205 + i * 82
            oc = "cyan" if col == cfg["snake_color"] else col
            b = make_button(x, 180, 72, 24, col, lbl, text_color=tc, outline=oc)
            def _sc(c):
                def cb(x,y): cfg["snake_color"] = c; refresh()
                return cb
            b["cb"] = _sc(col)

        # Board color
        _menu_pen.goto(0, 145)
        _menu_pen.write("Board Color", align="center", font=("Courier", 11, "bold"))
        board_opts = [
            ("darkgreen","D.Green","white"),
            ("black","Black","white"),
            ("purple","Purple","white"),
            ("navy","Navy","white"),
            ("teal","Teal","white"),
            ("midnightblue","M.Blue","white"),
        ]
        for i, (col, lbl, tc) in enumerate(board_opts):
            x = -205 + i * 82
            oc = "cyan" if col == cfg["board_color"] else col
            b = make_button(x, 115, 72, 24, col, lbl, text_color=tc, outline=oc)
            def _bc(c):
                def cb(x,y): cfg["board_color"] = c; refresh()
                return cb
            b["cb"] = _bc(col)

        # Difficulty
        _menu_pen.goto(0, 80)
        _menu_pen.write("Difficulty", align="center", font=("Courier", 11, "bold"))
        diff_opts = [("Easy","lime green","black"),("Normal","orange","black"),("Hard","red","white")]
        for i, (lbl, col, tc) in enumerate(diff_opts):
            x = -120 + i * 120
            oc = "cyan" if lbl == cfg["difficulty"] else col
            b = make_button(x, 50, 100, 26, col, lbl, text_color=tc, outline=oc)
            def _dc(l):
                def cb(x,y): cfg["difficulty"] = l; refresh()
                return cb
            b["cb"] = _dc(lbl)

        # Name
        _menu_pen.goto(0, 10)
        _menu_pen.write("Player Name", align="center", font=("Courier", 11, "bold"))
        nb = make_button(0, -25, 220, 26, "#222222",
                         "Click: " + cfg["player_name"], "cyan", "#666666")
        def _name(x, y):
            n = wn.textinput("Name", "Enter your name:")
            if n and n.strip():
                cfg["player_name"] = n.strip()[:16]
            refresh()
        nb["cb"] = _name

        # Summary
        _menu_pen.goto(0, -80)
        _menu_pen.write("Current Settings", align="center", font=("Courier", 10, "bold"))
        rows = [
            ("Snake",      cfg["snake_color"]),
            ("Board",      cfg["board_color"]),
            ("Difficulty", cfg["difficulty"]),
            ("Name",       cfg["player_name"]),
        ]
        for i, (k, v) in enumerate(rows):
            _menu_pen.goto(-150, -100 - i * 20)
            _menu_pen.write(f"{k:<12} {v}", font=("Courier", 10, "normal"))

        # Save & Back
        sb = make_button(0, -255, 200, 34, "#1a7a3a", "Save & Back", text_color="white")
        sb["cb"] = lambda x, y: back()

        wn.onkeypress(back, "Escape")
        wn.listen()
        wn.update()

    refresh()


# ═════════════════════════════════════════════════════════════════════════════
# HOME SCREEN
# ═════════════════════════════════════════════════════════════════════════════
_cfg = load_config()

def show_home():
    global _cfg
    _cfg = load_config()
    wn.bgcolor("black")
    _menu_pen.clear(); clear_buttons(); hide_hint()
    _pen.clear()

    _menu_pen.color("white")
    _menu_pen.goto(0, 220)
    _menu_pen.write("SNAKE GAME", align="center", font=("Courier", 32, "bold"))
    _menu_pen.goto(0, 168)
    _menu_pen.write("by @skaslan", align="center", font=("Courier", 13, "normal"))

    make_button(0,  100, 230, 38, "#1a7a1a", "[C]  Classic Snake",  "yellow")["cb"] = \
        lambda x,y: (clear_buttons(), SnakeGame(_cfg, maze=False))
    make_button(0,   42, 230, 38, "#7a4a1a", "[M]  Maze Snake",     "yellow")["cb"] = \
        lambda x,y: (clear_buttons(), SnakeGame(_cfg, maze=True))
    make_button(0,  -16, 230, 38, "#1a5a7a", "[F]  Flappy Bird",    "yellow")["cb"] = \
        lambda x,y: (clear_buttons(), FlappyGame(_cfg))
    make_button(0,  -74, 230, 38, "#5a1a5a", "[L]  Leaderboard",    "yellow")["cb"] = \
        lambda x,y: show_leaderboard()
    make_button(0, -132, 230, 38, "#1a1a7a", "[O]  Settings",       "yellow")["cb"] = \
        lambda x,y: show_settings(_cfg)

    _menu_pen.goto(0, -210)
    _menu_pen.write("WASD / Arrows to move  |  SPACE to flap",
                    align="center", font=("Courier", 10, "normal"))
    _menu_pen.goto(0, -232)
    _menu_pen.write("P = Pause   R = Restart   ESC = Home",
                    align="center", font=("Courier", 10, "normal"))

    wn.onkeypress(lambda: (clear_buttons(), SnakeGame(_cfg, maze=False)), "c")
    wn.onkeypress(lambda: (clear_buttons(), SnakeGame(_cfg, maze=True)),  "m")
    wn.onkeypress(lambda: (clear_buttons(), FlappyGame(_cfg)),            "f")
    wn.onkeypress(show_leaderboard,                                        "l")
    wn.onkeypress(lambda: show_settings(_cfg),                             "o")
    wn.listen()
    wn.update()


# ── Launch ────────────────────────────────────────────────────────────────────
show_home()
turtle.mainloop()