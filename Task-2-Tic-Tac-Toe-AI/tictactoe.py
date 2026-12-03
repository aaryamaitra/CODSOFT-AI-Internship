import tkinter as tk
from tkinter import messagebox
import math

# ================= COLORS =================

BG_COLOR = "#101827"
PANEL_COLOR = "#1E293B"
BUTTON_COLOR = "#334155"
ACCENT_COLOR = "#38BDF8"
TEXT_COLOR = "#F8FAFC"
X_COLOR = "#F87171"
O_COLOR = "#38BDF8"
GREEN = "#22C55E"

# ================= GAME VARIABLES =================

board = [""] * 9

human = "X"
computer = "O"

game_over = False
current_turn = "X"

human_wins = 0
computer_wins = 0
draws = 0

buttons = []
ai_job = None

WINNING_COMBINATIONS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6)
]


# ================= CHECK WINNER =================

def check_winner(current_board):

    for a, b, c in WINNING_COMBINATIONS:

        if (current_board[a] != "" and
            current_board[a] == current_board[b] and
            current_board[b] == current_board[c]):

            return current_board[a]

    return None


def is_draw(current_board):
    return all(cell != "" for cell in current_board)


# ================= MINIMAX =================

def minimax(current_board, depth, is_maximizing, alpha, beta):

    winner = check_winner(current_board)

    if winner == computer:
        return 10 - depth

    if winner == human:
        return depth - 10

    if is_draw(current_board):
        return 0

    if is_maximizing:

        best_score = -math.inf

        for i in range(9):

            if current_board[i] == "":

                current_board[i] = computer

                score = minimax(
                    current_board,
                    depth + 1,
                    False,
                    alpha,
                    beta
                )

                current_board[i] = ""

                best_score = max(best_score, score)
                alpha = max(alpha, best_score)

                if beta <= alpha:
                    break

        return best_score

    else:

        best_score = math.inf

        for i in range(9):

            if current_board[i] == "":

                current_board[i] = human

                score = minimax(
                    current_board,
                    depth + 1,
                    True,
                    alpha,
                    beta
                )

                current_board[i] = ""

                best_score = min(best_score, score)
                beta = min(beta, best_score)

                if beta <= alpha:
                    break

        return best_score


# ================= UPDATE SCORE =================

def update_score():

    human_score_label.config(text=str(human_wins))
    computer_score_label.config(text=str(computer_wins))
    draw_score_label.config(text=str(draws))


# ================= UPDATE BOARD =================

def update_board():

    for i in range(9):

        buttons[i].config(text=board[i])

        if board[i] == "X":
            buttons[i].config(fg=X_COLOR)

        elif board[i] == "O":
            buttons[i].config(fg=O_COLOR)

        else:
            buttons[i].config(fg=TEXT_COLOR)

        if game_over or current_turn != human or board[i] != "":
            buttons[i].config(state="disabled")
        else:
            buttons[i].config(state="normal")


# ================= FINISH GAME =================

def finish_game(result):

    global game_over
    global human_wins, computer_wins, draws

    if game_over:
        return

    game_over = True

    if result == human:
        human_wins += 1
        status_label.config(text="YOU WON!", fg=GREEN)
        message = "Congratulations! You Won!"

    elif result == computer:
        computer_wins += 1
        status_label.config(text="COMPUTER WINS!", fg=X_COLOR)
        message = "Computer Wins! Better Luck Next Time."

    else:
        draws += 1
        status_label.config(text="IT'S A DRAW!", fg=ACCENT_COLOR)
        message = "The Game is a Draw!"

    update_score()
    update_board()

    restart_button.place(relx=0.5, rely=0.94, anchor="center")

    messagebox.showinfo("Game Over", message)


# ================= AI MOVE =================

def ai_move():

    global current_turn, ai_job

    ai_job = None

    if game_over or current_turn != computer:
        return

    best_score = -math.inf
    best_move = None

    for i in range(9):

        if board[i] == "":

            board[i] = computer

            score = minimax(
                board,
                0,
                False,
                -math.inf,
                math.inf
            )

            board[i] = ""

            if score > best_score:
                best_score = score
                best_move = i

    if best_move is not None:

        board[best_move] = computer

        winner = check_winner(board)

        if winner:
            finish_game(winner)
            return

        if is_draw(board):
            finish_game("Draw")
            return

        current_turn = human

        status_label.config(
            text="YOUR TURN",
            fg=GREEN
        )

        update_board()


# ================= SCHEDULE AI =================

def schedule_ai_move():

    global ai_job

    if ai_job is not None:
        root.after_cancel(ai_job)

    ai_job = root.after(400, ai_move)


# ================= HUMAN MOVE =================

def human_move(position):

    global current_turn

    if game_over or current_turn != human:
        return

    if board[position] != "":
        return

    board[position] = human

    winner = check_winner(board)

    if winner:
        finish_game(winner)
        return

    if is_draw(board):
        finish_game("Draw")
        return

    current_turn = computer

    status_label.config(
        text="COMPUTER IS THINKING...",
        fg=ACCENT_COLOR
    )

    update_board()

    schedule_ai_move()


# ================= START NEW GAME =================

def new_game():

    global board, game_over
    global human, computer, current_turn, ai_job

    if ai_job is not None:
        root.after_cancel(ai_job)
        ai_job = None

    board = [""] * 9
    game_over = False

    human = symbol_choice.get()
    computer = "O" if human == "X" else "X"

    restart_button.place_forget()

    if first_choice.get() == "Computer":
        current_turn = computer
        status_label.config(text="COMPUTER IS THINKING...", fg=ACCENT_COLOR)
    else:
        current_turn = human
        status_label.config(text="YOUR TURN", fg=GREEN)

    update_board()

    if current_turn == computer:
        schedule_ai_move()

# ================= RESTART GAME =================

# ================= RESTART GAME =================

def restart_game():
    new_game()


# ================= RESET SCORE =================

def reset_score():

    global human_wins, computer_wins, draws

    answer = messagebox.askyesno(
        "Reset Score",
        "Are you sure you want to reset all scores?"
    )

    if answer:

        human_wins = 0
        computer_wins = 0
        draws = 0

        update_score()

        new_game()


# ================= EXIT GAME =================

def exit_game():

    if messagebox.askyesno(
        "Exit",
        "Are you sure you want to exit?"
    ):

        root.destroy()


# ================= MAIN WINDOW =================

# ================= MAIN WINDOW =================

root = tk.Tk()

root.title("Tic-Tac-Toe AI")
root.geometry("580x650")
root.resizable(False, False)
root.configure(bg=BG_COLOR)


# ================= TITLE =================

tk.Label(
    root,
    text="TIC-TAC-TOE AI",
    font=("Arial", 27, "bold"),
    bg=BG_COLOR,
    fg=ACCENT_COLOR
).pack(pady=(20, 5))

tk.Label(
    root,
    text="CHALLENGE THE UNBEATABLE AI",
    font=("Arial", 10, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR
).pack(pady=5)


# ================= PLAYER SETTINGS =================

settings_frame = tk.Frame(root, bg=PANEL_COLOR)
settings_frame.pack(pady=15, padx=30, fill="x")

tk.Label(
    settings_frame,
    text="CHOOSE YOUR SYMBOL",
    font=("Arial", 10, "bold"),
    bg=PANEL_COLOR,
    fg=TEXT_COLOR
).grid(row=0, column=0, padx=20, pady=12)

symbol_choice = tk.StringVar(value="X")

symbol_menu = tk.OptionMenu(
    settings_frame,
    symbol_choice,
    "X",
    "O"
)

symbol_menu.config(
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    width=8,
    font=("Arial", 11),
    highlightthickness=0
)

symbol_menu["menu"].config(
    bg=PANEL_COLOR,
    fg=TEXT_COLOR
)

symbol_menu.grid(row=0, column=1, padx=15)


tk.Label(
    settings_frame,
    text="WHO PLAYS FIRST?",
    font=("Arial", 10, "bold"),
    bg=PANEL_COLOR,
    fg=TEXT_COLOR
).grid(row=1, column=0, padx=20, pady=12)

first_choice = tk.StringVar(value="You")

first_menu = tk.OptionMenu(
    settings_frame,
    first_choice,
    "You",
    "Computer"
)

first_menu.config(
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    width=8,
    font=("Arial", 11),
    highlightthickness=0
)

first_menu["menu"].config(
    bg=PANEL_COLOR,
    fg=TEXT_COLOR
)

first_menu.grid(row=1, column=1, padx=15)


# ================= SCOREBOARD =================

score_frame = tk.Frame(root, bg=PANEL_COLOR)
score_frame.pack(padx=30, fill="x", pady=10)

tk.Label(
    score_frame,
    text="HUMAN WINS",
    font=("Arial", 10, "bold"),
    bg=PANEL_COLOR,
    fg=GREEN
).grid(row=0, column=0, padx=20, pady=12)

tk.Label(
    score_frame,
    text="COMPUTER WINS",
    font=("Arial", 10, "bold"),
    bg=PANEL_COLOR,
    fg=X_COLOR
).grid(row=0, column=1, padx=20, pady=12)

tk.Label(
    score_frame,
    text="DRAWS",
    font=("Arial", 10, "bold"),
    bg=PANEL_COLOR,
    fg=ACCENT_COLOR
).grid(row=0, column=2, padx=20, pady=12)

human_score_label = tk.Label(
    score_frame,
    text="0",
    font=("Arial", 23, "bold"),
    bg=PANEL_COLOR,
    fg=TEXT_COLOR
)
human_score_label.grid(row=1, column=0, pady=(0, 15))

computer_score_label = tk.Label(
    score_frame,
    text="0",
    font=("Arial", 23, "bold"),
    bg=PANEL_COLOR,
    fg=TEXT_COLOR
)
computer_score_label.grid(row=1, column=1, pady=(0, 15))

draw_score_label = tk.Label(
    score_frame,
    text="0",
    font=("Arial", 23, "bold"),
    bg=PANEL_COLOR,
    fg=TEXT_COLOR
)
draw_score_label.grid(row=1, column=2, pady=(0, 15))


# ================= GAME BOARD =================

board_frame = tk.Frame(root, bg=BG_COLOR)
board_frame.pack(pady=8)

for i in range(9):

    button = tk.Button(
        board_frame,
        text="",
        font=("Arial", 28, "bold"),
        width=4,
        height=1,
        bg=PANEL_COLOR,
        fg=TEXT_COLOR,
        activebackground=BUTTON_COLOR,
        relief="flat",
        cursor="hand2",
        command=lambda position=i: human_move(position)
    )

    button.grid(
        row=i // 3,
        column=i % 3,
        padx=5,
        pady=5
    )

    buttons.append(button)


# ================= GAME STATUS =================

status_label = tk.Label(
    root,
    text="YOUR TURN",
    font=("Arial", 15, "bold"),
    bg=BG_COLOR,
    fg=GREEN
)

status_label.pack(pady=12)


# ================= RESTART BUTTON =================

# Dedicated frame directly below the board/status.
# The button is hidden until the game finishes.

restart_frame = tk.Frame(root, bg=BG_COLOR)
restart_frame.pack(pady=3)

# ================= RESTART BUTTON =================

restart_button = tk.Button(
    root,
    text="↻ RESTART GAME",
    font=("Arial", 12, "bold"),
    bg=GREEN,
    fg=BG_COLOR,
    width=22,
    height=1,
    relief="flat",
    cursor="hand2",
    command=restart_game
)

restart_button.place_forget()


# ================= OTHER CONTROLS =================

control_frame = tk.Frame(root, bg=BG_COLOR)
control_frame.pack(pady=10)

reset_button = tk.Button(
    control_frame,
    text="RESET SCORE",
    font=("Arial", 12, "bold"),
    bg="#F59E0B",
    fg=BG_COLOR,
    width=18,
    height=2,
    command=reset_score
)

reset_button.grid(row=0, column=0, padx=10)

exit_button = tk.Button(
    control_frame,
    text="EXIT",
    font=("Arial", 12, "bold"),
    bg="#EF4444",
    fg="white",
    width=18,
    height=2,
    command=exit_game
)

exit_button.grid(row=0, column=1, padx=10)


# ================= FOOTER =================

tk.Label(
    root,
    text="POWERED BY MINIMAX + ALPHA-BETA PRUNING",
    font=("Arial", 9),
    bg=BG_COLOR,
    fg="#94A3B8"
).pack(pady=8)


# ================= START APPLICATION =================

update_score()
new_game()

root.mainloop()
