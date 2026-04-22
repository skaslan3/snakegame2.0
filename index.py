import turtle
import time
import random

# ── Game state ──────────────────────────────────────────────
delay = 0.05
score = 0
high_score = 0
segments = []

# Settings
snake_color = "black"
board_color = "green"
player_name = "Player"
difficulty = "Normal"

flappy_high_score = 0
breakout_high_score = 0

step = 10
buttons = []

# ── Food scaling thresholds ──────────────────────────────────
def get_target_food_count(snake_len):
    if snake_len < 3:
        return 1
    elif snake_len < 5:
        return 2
    elif snake_len < 8:
        return 3
    elif snake_len < 10:
        return 4
    else:
        return 5

# ── Screen ──────────────────────────────────────────────────
wn = turtle.Screen()
wn.title("Snake Game by @skaslan")
wn.bgcolor("black")
wn.setup(width=600, height=600)
wn.tracer(0)

# ── Turtles ─────────────────────────────────────────────────
head = turtle.Turtle()
head.speed(0)
head.shape("square")
head.color(snake_color)
head.penup()
head.goto(0, 0)
head.direction = "stop"
head.hideturtle()

food = turtle.Turtle()
food.speed(0)
food.shape("circle")
food.color("red")
food.penup()
food.goto(0, 100)
food.hideturtle()

pen = turtle.Turtle()
pen.speed(0)
pen.penup()
pen.hideturtle()
pen.color("white")
pen.goto(0, -260)

menu_pen = turtle.Turtle()
menu_pen.speed(0)
menu_pen.penup()
menu_pen.hideturtle()
menu_pen.color("white")

esc_pen = turtle.Turtle()
esc_pen.speed(0)
esc_pen.penup()
esc_pen.hideturtle()
esc_pen.color("white")

death_pen = turtle.Turtle()
death_pen.speed(0)
death_pen.penup()
death_pen.hideturtle()
death_pen.color("white")

EXTRA_FOOD_COLORS = ["red", "red", "red", "blue"]
extra_foods = []
for _col in EXTRA_FOOD_COLORS:
    _f = turtle.Turtle()
    _f.speed(0)
    _f.shape("circle")
    _f.color(_col)
    _f.penup()
    _f.goto(2000, 2000)
    _f.hideturtle()
    extra_foods.append(_f)

blue_food = extra_foods[3]

def random_food_pos():
    return random.randint(-270, 270), random.randint(-270, 270)

def place_food(ft):
    ft.goto(*random_food_pos())
    ft.showturtle()

def park_food(ft):
    ft.goto(2000, 2000)
    ft.hideturtle()

def sync_food_count(target):
    for i, ef in enumerate(extra_foods):
        is_blue_slot = (i == 3)
        if is_blue_slot:
            if target >= 5:
                if ef.xcor() >= 1000:
                    place_food(ef)
            else:
                if ef.xcor() < 1000:
                    park_food(ef)
        else:
            if i < target - 1:
                if ef.xcor() >= 1000:
                    place_food(ef)
            else:
                if ef.xcor() < 1000:
                    park_food(ef)

# ── Button helpers ───────────────────────────────────────────
def clear_buttons():
    for b in buttons:
        b["cb"] = None
        b["bg"].clearstamps()
        b["bg"].hideturtle()
        b["lbl"].clear()
        b["lbl"].hideturtle()
    buttons.clear()

def make_button(x, y, width, height, fill_color, text, text_color="white", outline_color=None):
    bg = turtle.Turtle()
    bg.speed(0); bg.shape("square"); bg.penup()
    bg.color(outline_color or fill_color, fill_color)
    bg.shapesize(height / 20, width / 20)
    bg.goto(x, y)
    bg.stamp()
    bg.hideturtle()

    lbl = turtle.Turtle()
    lbl.speed(0); lbl.penup(); lbl.hideturtle()
    lbl.color(text_color)
    lbl.goto(x, y - 8)
    lbl.write(text, align="center", font=("Courier", 13, "bold"))

    btn_data = {"x": x, "y": y, "w": width / 2, "h": height / 2, "cb": None, "bg": bg, "lbl": lbl}
    buttons.append(btn_data)
    return btn_data

def _on_screen_click(x, y):
    for b in buttons:
        if b["cb"] and abs(x - b["x"]) <= b["w"] and abs(y - b["y"]) <= b["h"]:
            b["cb"](x, y)
            break
    wn.listen()

wn.onclick(_on_screen_click)

def show_esc_hint(label="← ESC  Home"):
    esc_pen.clear()
    esc_pen.goto(-285, 265)
    esc_pen.color("white")
    esc_pen.write(label, font=("Courier", 10, "bold"))

def hide_esc_hint():
    esc_pen.clear()

# ── Direction functions ──────────────────────────────────────
def go_up():
    if head.direction != "down":
        head.direction = "up"

def go_down():
    if head.direction != "up":
        head.direction = "down"

def go_left():
    if head.direction != "right":
        head.direction = "left"

def go_right():
    if head.direction != "left":
        head.direction = "right"

def move():
    if head.direction == "up":
        head.sety(head.ycor() + step)
    if head.direction == "down":
        head.sety(head.ycor() - step)
    if head.direction == "left":
        head.setx(head.xcor() - step)
    if head.direction == "right":
        head.setx(head.xcor() + step)

# ── Death Screen ─────────────────────────────────────────────
def show_death_screen(final_score, is_high_score, on_retry, on_home, hs_value=None):
    clear_buttons()
    hide_esc_hint()
    death_pen.clear()

    overlay = turtle.Turtle()
    overlay.speed(0)
    overlay.shape("square")
    overlay.color("black", "black")
    overlay.shapesize(15, 30)
    overlay.penup()
    overlay.goto(0, 0)
    overlay.stamp()
    overlay.hideturtle()

    death_pen.color("red")
    death_pen.goto(0, 160)
    death_pen.write("GAME OVER", align="center", font=("Courier", 36, "bold"))

    death_pen.color("white")
    death_pen.goto(0, 110)
    death_pen.write("💀", align="center", font=("Arial", 36, "normal"))

    death_pen.color("white")
    death_pen.goto(0, 55)
    death_pen.write("Score: {}".format(final_score), align="center", font=("Courier", 20, "bold"))

    death_pen.goto(0, 20)
    if is_high_score:
        death_pen.color("gold")
        death_pen.write("🏆  NEW HIGH SCORE!  🏆", align="center", font=("Courier", 14, "bold"))
    else:
        death_pen.color("#aaaaaa")
        display_hs = hs_value if hs_value is not None else high_score
        death_pen.write("High Score: {}".format(display_hs), align="center", font=("Courier", 14, "normal"))

    retry_btn = make_button(0, -50,  220, 44, "#1a7a1a", "↺  Retry",     text_color="yellow", outline_color="#4aff4a")
    home_btn  = make_button(0, -115, 220, 44, "#1a1a7a", "⌂  Main Menu", text_color="yellow", outline_color="#4a4aff")

    def _retry(x, y):
        death_pen.clear()
        overlay.clearstamps()
        overlay.goto(2000, 2000)
        clear_buttons()
        on_retry()

    def _home(x, y):
        death_pen.clear()
        overlay.clearstamps()
        overlay.goto(2000, 2000)
        clear_buttons()
        on_home()

    retry_btn["cb"] = _retry
    home_btn["cb"]  = _home

    wn.onkeypress(_retry, "r")
    wn.onkeypress(lambda: _home(0, 0), "Escape")
    wn.listen()
    wn.update()

# ── Win Screen ───────────────────────────────────────────────
def show_win_screen(final_score, on_retry, on_home):
    clear_buttons()
    hide_esc_hint()
    death_pen.clear()

    overlay = turtle.Turtle()
    overlay.speed(0)
    overlay.shape("square")
    overlay.color("black", "black")
    overlay.shapesize(15, 30)
    overlay.penup()
    overlay.goto(0, 0)
    overlay.stamp()
    overlay.hideturtle()

    death_pen.color("gold")
    death_pen.goto(0, 160)
    death_pen.write("YOU WIN!", align="center", font=("Courier", 36, "bold"))

    death_pen.color("white")
    death_pen.goto(0, 110)
    death_pen.write("🏆", align="center", font=("Arial", 36, "normal"))

    death_pen.color("white")
    death_pen.goto(0, 55)
    death_pen.write("Score: {}".format(final_score), align="center", font=("Courier", 20, "bold"))

    death_pen.color("lime green")
    death_pen.goto(0, 20)
    death_pen.write("All bricks cleared!", align="center", font=("Courier", 13, "normal"))

    retry_btn = make_button(0, -50,  220, 44, "#1a7a1a", "↺  Play Again", text_color="yellow", outline_color="#4aff4a")
    home_btn  = make_button(0, -115, 220, 44, "#1a1a7a", "⌂  Main Menu",  text_color="yellow", outline_color="#4a4aff")

    def _retry(x, y):
        death_pen.clear()
        overlay.clearstamps()
        overlay.goto(2000, 2000)
        clear_buttons()
        on_retry()

    def _home(x, y):
        death_pen.clear()
        overlay.clearstamps()
        overlay.goto(2000, 2000)
        clear_buttons()
        on_home()

    retry_btn["cb"] = _retry
    home_btn["cb"]  = _home

    wn.onkeypress(_retry, "r")
    wn.onkeypress(lambda: _home(0, 0), "Escape")
    wn.listen()
    wn.update()

# ── Reset (internal) ─────────────────────────────────────────
def _do_reset():
    global score
    head.goto(0, 0)
    head.direction = "stop"
    for seg in segments:
        seg.goto(1000, 1000)
    segments.clear()
    score = 0
    for ef in extra_foods:
        park_food(ef)
    pen.clear()

# ── Settings screen ──────────────────────────────────────────
def show_settings():
    global snake_color, board_color, difficulty, delay, player_name

    wn.bgcolor("black")
    menu_pen.clear()
    clear_buttons()
    hide_esc_hint()

    def back_to_home():
        wn.onkeypress(None, "Escape")
        hide_esc_hint()
        show_home()

    def refresh():
        menu_pen.clear()
        clear_buttons()
        show_esc_hint("← ESC  Home")

        menu_pen.color("white")
        menu_pen.goto(0, 245)
        menu_pen.write("SETTINGS", align="center", font=("Courier", 24, "bold"))

        menu_pen.goto(0, 200)
        menu_pen.write("Snake Color", align="center", font=("Courier", 12, "bold"))

        snake_options = [
            ("black", "Black", "white"),
            ("red", "Red", "white"),
            ("blue", "Blue", "white"),
            ("yellow", "Yellow", "black"),
            ("white", "White", "black"),
            ("orange", "Orange", "white"),
        ]
        for i, (col, label, txt_col) in enumerate(snake_options):
            x = -210 + i * 82
            outline = "cyan" if col == snake_color else col
            btn = make_button(x, 168, 72, 26, col, label, text_color=txt_col, outline_color=outline)
            def make_snake_cb(c):
                def cb(x, y):
                    global snake_color
                    snake_color = c
                    refresh()
                return cb
            btn["cb"] = make_snake_cb(col)

        menu_pen.goto(0, 130)
        menu_pen.write("Board Color", align="center", font=("Courier", 12, "bold"))

        board_options = [
            ("green", "Green", "white"),
            ("black", "Black", "white"),
            ("purple", "Purple", "white"),
            ("navy", "Navy", "white"),
            ("teal", "Teal", "white"),
            ("darkgreen", "D.Green", "white"),
        ]
        for i, (col, label, txt_col) in enumerate(board_options):
            x = -210 + i * 82
            outline = "cyan" if col == board_color else col
            btn = make_button(x, 98, 72, 26, col, label, text_color=txt_col, outline_color=outline)
            def make_board_cb(c):
                def cb(x, y):
                    global board_color
                    board_color = c
                    refresh()
                return cb
            btn["cb"] = make_board_cb(col)

        menu_pen.goto(0, 60)
        menu_pen.write("Difficulty", align="center", font=("Courier", 12, "bold"))

        diff_options = [
            ("Easy", "lime green", "black", 0.08),
            ("Normal", "orange", "black", 0.05),
            ("Hard", "red", "white", 0.025),
        ]
        for i, (label, col, txt_col, spd) in enumerate(diff_options):
            x = -120 + i * 120
            outline = "cyan" if label == difficulty else col
            btn = make_button(x, 28, 100, 26, col, label, text_color=txt_col, outline_color=outline)
            def make_diff_cb(lbl, spd):
                def cb(x, y):
                    global difficulty, delay
                    difficulty = lbl
                    delay = spd
                    refresh()
                return cb
            btn["cb"] = make_diff_cb(label, spd)

        menu_pen.goto(0, -20)
        menu_pen.write("Player Name", align="center", font=("Courier", 12, "bold"))

        name_btn = make_button(0, -55, 200, 26, "#333333", "Click to enter name: " + player_name, "cyan", "#888888")
        def enter_name(x, y):
            global player_name
            name = wn.textinput("Name", "Enter your name:")
            if name:
                player_name = name
            refresh()
        name_btn["cb"] = enter_name

        menu_pen.goto(0, -110)
        menu_pen.write("Current Settings", align="center", font=("Courier", 11, "bold"))
        menu_pen.goto(-150, -133)
        menu_pen.write("Snake:       " + snake_color, font=("Courier", 10, "normal"))
        menu_pen.goto(-150, -153)
        menu_pen.write("Board:       " + board_color, font=("Courier", 10, "normal"))
        menu_pen.goto(-150, -173)
        menu_pen.write("Difficulty:  " + difficulty, font=("Courier", 10, "normal"))
        menu_pen.goto(-150, -193)
        menu_pen.write("Name:        " + player_name, font=("Courier", 10, "normal"))

        wn.onkeypress(back_to_home, "Escape")
        wn.listen()
        wn.update()

    refresh()

# ── Flappy Snake ─────────────────────────────────────────────
flappy_pipes = []

def begin_flappy():
    global flappy_high_score

    for key in ["c", "m", "f", "o", "b", "Escape"]:
        wn.onkeypress(None, key)

    menu_pen.clear()
    hide_esc_hint()
    wn.bgcolor("skyblue")

    GRAVITY       = -0.8
    FLAP_POWER    = 8
    PIPE_SPEED    = 4
    PIPE_W        = 30
    GAP           = 120
    PIPE_SPAWN_X  = 310
    PIPE_INTERVAL = 90
    GROUND        = -270
    CEILING       =  270

    head.color(snake_color)
    head.shape("square")
    head.goto(-150, 0)
    head.showturtle()

    vy         = [0.0]
    score_f    = [0]
    frame      = [0]
    alive      = [True]
    going_home = [False]

    flappy_pipes.clear()

    def make_pipe():
        gap_center = random.randint(-100, 100)
        top_h = CEILING - (gap_center + GAP // 2)
        bot_h = (gap_center - GAP // 2) - GROUND

        top = turtle.Turtle()
        top.speed(0); top.shape("square"); top.color("green")
        top.penup()
        top.shapesize(top_h / 20, PIPE_W / 20)
        top.goto(PIPE_SPAWN_X, CEILING - top_h / 2)

        bot = turtle.Turtle()
        bot.speed(0); bot.shape("square"); bot.color("green")
        bot.penup()
        bot.shapesize(bot_h / 20, PIPE_W / 20)
        bot.goto(PIPE_SPAWN_X, GROUND + bot_h / 2)

        flappy_pipes.append([top, bot, PIPE_SPAWN_X, gap_center, False])

    def flap():
        if alive[0]:
            vy[0] = FLAP_POWER

    def go_home():
        if going_home[0]:
            return
        going_home[0] = True
        alive[0] = False
        wn.onkeypress(None, "Escape")
        wn.onkeypress(None, "space")
        wn.onkeypress(None, "w")
        hide_esc_hint()
        head.hideturtle()
        for top, bot, *_ in flappy_pipes:
            top.goto(2000, 2000); bot.goto(2000, 2000)
        flappy_pipes.clear()
        pen.clear()
        show_home()

    wn.onkeypress(flap, "space")
    wn.onkeypress(flap, "w")
    wn.onkeypress(go_home, "Escape")
    wn.listen()
    show_esc_hint("← ESC  Home")

    death_active_f = [False]

    def update_hud():
        pen.clear()
        pen.write("{} | Score: {}  Best: {}".format(player_name, score_f[0], flappy_high_score),
                  align="center", font=("Courier", 14, "normal"))

    def do_reset_flappy():
        vy[0] = 0.0
        score_f[0] = 0
        head.goto(-150, 0)
        for top, bot, *_ in flappy_pipes:
            top.goto(2000, 2000); bot.goto(2000, 2000)
        flappy_pipes.clear()
        frame[0] = 0
        alive[0] = True
        death_active_f[0] = False
        wn.bgcolor("skyblue")
        head.showturtle()
        update_hud()
        show_esc_hint("← ESC  Home")
        wn.onkeypress(flap, "space")
        wn.onkeypress(flap, "w")
        wn.onkeypress(go_home, "Escape")
        wn.onkeypress(None, "r")
        wn.listen()
        wn.update()

    def trigger_flappy_death():
        death_active_f[0] = True
        wn.onkeypress(None, "space")
        wn.onkeypress(None, "w")
        wn.onkeypress(None, "Escape")

        final_score = score_f[0]
        new_hs = (final_score > 0 and final_score >= flappy_high_score)

        time.sleep(0.4)
        head.hideturtle()

        for top, bot, *_ in flappy_pipes:
            top.goto(2000, 2000)
            bot.goto(2000, 2000)
        wn.update()

        def on_retry():
            do_reset_flappy()

        def on_home_f():
            if going_home[0]:
                return
            going_home[0] = True
            death_active_f[0] = False
            wn.onkeypress(None, "Escape")
            wn.onkeypress(None, "r")
            hide_esc_hint()
            head.hideturtle()
            for top, bot, *_ in flappy_pipes:
                top.goto(2000, 2000); bot.goto(2000, 2000)
            flappy_pipes.clear()
            pen.clear()
            show_home()

        show_death_screen(final_score, new_hs, on_retry, on_home_f, hs_value=flappy_high_score)

    update_hud()

    while not going_home[0]:
        try:
            wn.update()
        except:
            break

        if death_active_f[0] or not alive[0]:
            time.sleep(0.016)
            continue

        frame[0] += 1

        vy[0] += GRAVITY
        vy[0] = max(vy[0], -14)
        head.sety(head.ycor() + vy[0])
        head.setheading(0)

        if frame[0] % PIPE_INTERVAL == 0:
            make_pipe()

        hit = False
        for pipe in flappy_pipes:
            top, bot, px, gap_center, scored = pipe
            px -= PIPE_SPEED
            pipe[2] = px
            top.setx(px)
            bot.setx(px)

            hx, hy = head.xcor(), head.ycor()

            if not scored and px < hx - 20:
                pipe[4] = True
                score_f[0] += 1
                if score_f[0] > flappy_high_score:
                    flappy_high_score = score_f[0]
                update_hud()

            if abs(hx - px) < PIPE_W + 10:
                if hy > (gap_center + GAP // 2) or hy < (gap_center - GAP // 2):
                    hit = True

        if head.ycor() >= CEILING or head.ycor() <= GROUND:
            hit = True

        if hit:
            alive[0] = False
            trigger_flappy_death()

        time.sleep(0.016)

# ── Breakout ─────────────────────────────────────────────────
def begin_breakout():
    global breakout_high_score

    for key in ["c", "m", "f", "o", "b", "Escape"]:
        wn.onkeypress(None, key)

    menu_pen.clear()
    hide_esc_hint()
    wn.bgcolor("black")

    # ── Constants ────────────────────────────────────────────
    PADDLE_W    = 5.0     # shapesize x-stretch (100px wide)
    PADDLE_H    = 0.5
    PADDLE_Y    = -240
    PADDLE_STEP = 20
    BALL_SPEED  = 4.0
    WALL_L      = -290
    WALL_R      =  290
    WALL_TOP    =  280
    DEATH_LINE  = -270

    BRICK_COLS  = 10
    BRICK_ROWS  = 5
    BRICK_W     = 50
    BRICK_H     = 16
    BRICK_PAD   = 4
    BRICK_TOP   = 220

    BRICK_COLORS = ["red", "orange", "yellow", "lime green", "cyan"]
    BRICK_PTS    = [50, 40, 30, 20, 10]

    # ── Paddle ───────────────────────────────────────────────
    paddle = turtle.Turtle()
    paddle.speed(0); paddle.shape("square"); paddle.color("white")
    paddle.shapesize(PADDLE_H, PADDLE_W)
    paddle.penup(); paddle.goto(0, PADDLE_Y)

    # ── Ball ─────────────────────────────────────────────────
    ball = turtle.Turtle()
    ball.speed(0); ball.shape("circle"); ball.color("white")
    ball.shapesize(0.5, 0.5)
    ball.penup(); ball.goto(0, PADDLE_Y + 20)

    # ── Bricks ───────────────────────────────────────────────
    bricks = []

    def build_bricks():
        total_w = BRICK_COLS * (BRICK_W + BRICK_PAD) - BRICK_PAD
        start_x = -total_w / 2 + BRICK_W / 2
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                bx = start_x + col * (BRICK_W + BRICK_PAD)
                by = BRICK_TOP - row * (BRICK_H + BRICK_PAD)
                t = turtle.Turtle()
                t.speed(0); t.shape("square")
                t.color(BRICK_COLORS[row])
                t.shapesize(BRICK_H / 20, BRICK_W / 20)
                t.penup(); t.goto(bx, by)
                bricks.append([t, True, row])

    def clear_bricks():
        for entry in bricks:
            entry[0].goto(2000, 2000)
            entry[0].hideturtle()
        bricks.clear()

    build_bricks()

    # ── State ────────────────────────────────────────────────
    bk_score   = [0]
    lives      = [3]
    bx_vel     = [BALL_SPEED]
    by_vel     = [BALL_SPEED]
    going_home = [False]
    dead_flag  = [False]
    paddle_dx  = [0]

    def update_hud():
        pen.clear()
        pen.write("{} | Score: {}  Best: {}  Lives: {}".format(
            player_name, bk_score[0], breakout_high_score, "♥ " * lives[0]),
            align="center", font=("Courier", 12, "normal"))

    update_hud()
    show_esc_hint("← ESC  Home  |  A/D or ←/→ paddle")

    # ── Controls ─────────────────────────────────────────────
    def paddle_left():  paddle_dx[0] = -PADDLE_STEP
    def paddle_right(): paddle_dx[0] =  PADDLE_STEP
    def paddle_stop():  paddle_dx[0] =  0

    def go_home():
        if going_home[0]:
            return
        going_home[0] = True
        dead_flag[0]  = True
        for k in ["a", "d", "Left", "Right", "Escape", "r"]:
            wn.onkeypress(None, k)
            wn.onkeyrelease(None, k)
        hide_esc_hint()
        paddle.goto(2000, 2000); paddle.hideturtle()
        ball.goto(2000, 2000);   ball.hideturtle()
        clear_bricks()
        pen.clear()
        death_pen.clear()
        show_home()

    wn.onkeypress(paddle_left,  "a")
    wn.onkeypress(paddle_left,  "Left")
    wn.onkeypress(paddle_right, "d")
    wn.onkeypress(paddle_right, "Right")
    wn.onkeyrelease(paddle_stop, "a")
    wn.onkeyrelease(paddle_stop, "d")
    wn.onkeyrelease(paddle_stop, "Left")
    wn.onkeyrelease(paddle_stop, "Right")
    wn.onkeypress(go_home, "Escape")
    wn.listen()

    def reset_ball():
        ball.goto(paddle.xcor(), PADDLE_Y + 20)
        bx_vel[0] = BALL_SPEED * random.choice([-1, 1])
        by_vel[0] = BALL_SPEED

    reset_ball()

    def rebind_controls():
        wn.onkeypress(paddle_left,  "a")
        wn.onkeypress(paddle_left,  "Left")
        wn.onkeypress(paddle_right, "d")
        wn.onkeypress(paddle_right, "Right")
        wn.onkeyrelease(paddle_stop, "a")
        wn.onkeyrelease(paddle_stop, "d")
        wn.onkeyrelease(paddle_stop, "Left")
        wn.onkeyrelease(paddle_stop, "Right")
        wn.onkeypress(go_home, "Escape")
        wn.onkeypress(None, "r")
        wn.listen()

    # ── Main loop ────────────────────────────────────────────
    while not going_home[0]:
        try:
            wn.update()
        except:
            break

        if dead_flag[0]:
            time.sleep(0.016)
            continue

        # Move paddle
        nx = paddle.xcor() + paddle_dx[0]
        nx = max(-240, min(240, nx))
        paddle.setx(nx)

        # Move ball
        ball.setx(ball.xcor() + bx_vel[0])
        ball.sety(ball.ycor() + by_vel[0])

        bx, by_ = ball.xcor(), ball.ycor()

        # Wall bounces (sides & top)
        if bx >= WALL_R:
            bx_vel[0] = -abs(bx_vel[0])
        if bx <= WALL_L:
            bx_vel[0] =  abs(bx_vel[0])
        if by_ >= WALL_TOP:
            by_vel[0] = -abs(by_vel[0])

        # Paddle bounce
        px = paddle.xcor()
        if (PADDLE_Y - 8 <= by_ <= PADDLE_Y + 10 and
                abs(bx - px) <= PADDLE_W * 10 + 5):
            by_vel[0] = abs(by_vel[0])
            offset = (bx - px) / (PADDLE_W * 10)
            bx_vel[0] = BALL_SPEED * offset * 2.5
            # Clamp so ball never goes nearly horizontal
            bx_vel[0] = max(-BALL_SPEED * 1.5, min(BALL_SPEED * 1.5, bx_vel[0]))

        # Ball lost
        if by_ < DEATH_LINE:
            lives[0] -= 1
            update_hud()
            if lives[0] <= 0:
                dead_flag[0] = True
                for k in ["a", "d", "Left", "Right", "Escape"]:
                    wn.onkeypress(None, k)
                    wn.onkeyrelease(None, k)
                ball.hideturtle()
                new_hs = bk_score[0] > 0 and bk_score[0] >= breakout_high_score

                def on_retry_bk():
                    dead_flag[0]  = False
                    bk_score[0]   = 0
                    lives[0]      = 3
                    clear_bricks()
                    build_bricks()
                    paddle.goto(0, PADDLE_Y)
                    paddle.showturtle()
                    ball.showturtle()
                    reset_ball()
                    update_hud()
                    wn.bgcolor("black")
                    show_esc_hint("← ESC  Home  |  A/D or ←/→ paddle")
                    rebind_controls()
                    wn.update()

                show_death_screen(bk_score[0], new_hs, on_retry_bk, go_home,
                                  hs_value=breakout_high_score)
            else:
                time.sleep(0.5)
                reset_ball()
            continue

        # Brick collisions
        for entry in bricks:
            t, alive_b, row = entry
            if not alive_b:
                continue
            if (abs(bx - t.xcor()) < BRICK_W / 2 + 5 and
                    abs(by_ - t.ycor()) < BRICK_H / 2 + 5):
                entry[1] = False
                t.goto(2000, 2000)
                t.hideturtle()
                pts = BRICK_PTS[row]
                bk_score[0] += pts
                if bk_score[0] > breakout_high_score:
                    breakout_high_score = bk_score[0]
                update_hud()
                # Reflect: if hit from side bounce x, else bounce y
                if abs(by_ - t.ycor()) > BRICK_H / 2 - 2:
                    by_vel[0] *= -1
                else:
                    bx_vel[0] *= -1
                break

        # Win condition
        if all(not e[1] for e in bricks):
            dead_flag[0] = True
            for k in ["a", "d", "Left", "Right", "Escape"]:
                wn.onkeypress(None, k)
                wn.onkeyrelease(None, k)
            ball.hideturtle()

            def on_retry_win():
                dead_flag[0]  = False
                bk_score[0]   = 0
                lives[0]      = 3
                clear_bricks()
                build_bricks()
                paddle.goto(0, PADDLE_Y)
                paddle.showturtle()
                ball.showturtle()
                reset_ball()
                update_hud()
                wn.bgcolor("black")
                show_esc_hint("← ESC  Home  |  A/D or ←/→ paddle")
                rebind_controls()
                wn.update()

            show_win_screen(bk_score[0], on_retry_win, go_home)

        time.sleep(0.016)

# ── Classic / Maze game ──────────────────────────────────────
def begin_game():
    global score, high_score

    for key in ["c", "m", "f", "o", "b", "Escape"]:
        wn.onkeypress(None, key)

    menu_pen.clear()
    hide_esc_hint()
    wn.bgcolor(board_color)

    head.color(snake_color)
    head.goto(0, 0)
    head.direction = "up"
    head.showturtle()

    food.goto(*random_food_pos())
    food.showturtle()
    for ef in extra_foods:
        park_food(ef)

    pen.clear()
    pen.write("{} | Score: {} High Score: {} | Food: 1".format(player_name, score, high_score),
              align="center", font=("Courier", 14, "normal"))

    show_esc_hint("← ESC  Home")

    death_active = [False]
    going_home   = [False]

    def go_home():
        if going_home[0]:
            return
        going_home[0] = True
        wn.onkeypress(None, "Escape")
        wn.onkeypress(None, "r")
        hide_esc_hint()
        head.hideturtle()
        food.hideturtle()
        for ef in extra_foods:
            park_food(ef)
            ef.hideturtle()
        pen.clear()
        death_pen.clear()
        for seg in segments:
            seg.goto(1000, 1000)
        segments.clear()
        show_home()

    def trigger_death():
        global score, high_score
        death_active[0] = True

        wn.onkeypress(None, "w")
        wn.onkeypress(None, "a")
        wn.onkeypress(None, "s")
        wn.onkeypress(None, "d")
        wn.onkeypress(None, "Escape")

        final_score = score
        new_hs = (score > 0 and score >= high_score and len(segments) > 0)

        time.sleep(0.4)

        head.hideturtle()
        for seg in segments:
            seg.goto(1000, 1000)

        def on_retry():
            death_active[0] = False
            death_pen.clear()
            global score
            score = 0
            segments.clear()
            for ef in extra_foods:
                park_food(ef)

            wn.bgcolor(board_color)

            head.color(snake_color)
            head.goto(0, 0)
            head.direction = "up"
            head.showturtle()
            food.goto(*random_food_pos())
            food.showturtle()

            pen.clear()
            pen.write("{} | Score: {} High Score: {} | Food: 1".format(
                player_name, score, high_score),
                align="center", font=("Courier", 14, "normal"))

            show_esc_hint("← ESC  Home")

            wn.onkeypress(go_up, "w")
            wn.onkeypress(go_down, "s")
            wn.onkeypress(go_left, "a")
            wn.onkeypress(go_right, "d")
            wn.onkeypress(go_home, "Escape")
            wn.onkeypress(None, "r")
            wn.listen()
            wn.update()

        show_death_screen(final_score, new_hs, on_retry, go_home)

    wn.onkeypress(go_up, "w")
    wn.onkeypress(go_down, "s")
    wn.onkeypress(go_left, "a")
    wn.onkeypress(go_right, "d")
    wn.onkeypress(go_home, "Escape")
    wn.listen()

    while not going_home[0]:
        try:
            wn.update()
        except:
            break

        if death_active[0]:
            time.sleep(0.05)
            continue

        if head.xcor() > 290 or head.xcor() < -290 or head.ycor() > 290 or head.ycor() < -290:
            food.hideturtle()
            trigger_death()
            continue

        all_foods = [food] + extra_foods
        for ft in all_foods:
            if ft.xcor() >= 1000:
                continue
            if head.distance(ft) < 15:
                ft.goto(*random_food_pos())

                is_blue = (ft is blue_food)
                segments_to_add = 2 if is_blue else 1
                score_gain = 20 if is_blue else 10

                for _ in range(segments_to_add):
                    new_segment = turtle.Turtle()
                    new_segment.speed(0)
                    new_segment.shape("square")
                    new_segment.color("grey")
                    new_segment.penup()
                    segments.append(new_segment)

                score += score_gain
                if score > high_score:
                    high_score = score

                target = get_target_food_count(len(segments))
                sync_food_count(target)

                blue_tag = " [+BLUE x2!]" if is_blue else ""
                pen.clear()
                pen.write(
                    "{} | Score: {} High Score: {} | Food: {}{}".format(
                        player_name, score, high_score, target, blue_tag),
                    align="center", font=("Courier", 14, "normal"))
                break

        for index in range(len(segments) - 1, 0, -1):
            segments[index].goto(segments[index - 1].xcor(), segments[index - 1].ycor())

        if segments:
            segments[0].goto(head.xcor(), head.ycor())

        for segment in segments[3:]:
            if segment.distance(head) < 10:
                food.hideturtle()
                trigger_death()
                break

        if not death_active[0]:
            move()
        time.sleep(delay)

# ── Entry points ─────────────────────────────────────────────
def start_classic(x=None, y=None):
    clear_buttons()
    begin_game()

def start_flappy(x=None, y=None):
    clear_buttons()
    begin_flappy()

def start_breakout(x=None, y=None):
    clear_buttons()
    begin_breakout()

def open_settings(x=None, y=None):
    clear_buttons()
    show_settings()

# ── Home screen ──────────────────────────────────────────────
def show_home():
    wn.bgcolor("black")
    head.hideturtle()
    food.hideturtle()
    menu_pen.clear()
    clear_buttons()
    hide_esc_hint()

    menu_pen.color("white")
    menu_pen.goto(0, 230)
    menu_pen.write("🐍 SNAKE GAME", align="center", font=("Courier", 28, "bold"))
    menu_pen.goto(0, 185)
    menu_pen.write("by @skaslan", align="center", font=("Courier", 13, "normal"))

    make_button(0,  140, 220, 38, "#1a7a1a", "▶  Snake",       text_color="yellow")["cb"] = start_classic
    make_button(0,   70, 220, 38, "#1a5a7a", "▶  Flappy Bird", text_color="yellow")["cb"] = start_flappy
    make_button(0,    0, 220, 38, "#5a1a5a", "▶  Breakout",    text_color="yellow")["cb"] = start_breakout
    make_button(0,  -70, 220, 38, "#1a1a7a", "⚙  Settings",   text_color="yellow")["cb"] = open_settings

    menu_pen.goto(0, -140)
    menu_pen.write("C=Snake  F=Flappy  B=Breakout  O=Settings",
                   align="center", font=("Courier", 10, "normal"))

    wn.onkeypress(start_classic,  "c")
    wn.onkeypress(start_flappy,   "f")
    wn.onkeypress(start_breakout, "b")
    wn.onkeypress(open_settings,  "o")
    wn.listen()
    wn.update()

# ── Launch ───────────────────────────────────────────────────
show_home()
turtle.mainloop()