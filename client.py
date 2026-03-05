import socket
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import pickle
import os

# Read server configuration from environment variables or use defaults
SERVER_IP = os.getenv("SKIP_LIST_SERVER", "localhost")
PORT = int(os.getenv("SKIP_LIST_PORT", "55555"))

class ClientApp:
    def __init__(self):
        self.username = None
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.connect((SERVER_IP, PORT))
        except Exception as e:
            tk.messagebox.showerror("Connection Error", f"Cannot connect: {e}")
            return

        self.opponent = None
        self.is_my_turn = False
        self.game_active = False
        self.board_state = [["" for _ in range(3)] for _ in range(3)]
        self.winner_shown = False
        self.last_winner = None

        self.create_ui()
        threading.Thread(target=self.listen_server, daemon=True).start()
        self.root.mainloop()

    # ---------------- UI ----------------
    def create_ui(self):
        self.root = tk.Tk()
        self.root.title("SkipList Tic-Tac-Toe")
        self.root.geometry("850x750")
        self.root.configure(bg="#e6f2ff")

        # Scrollable canvas
        main_canvas = tk.Canvas(self.root, bg="#e6f2ff")
        main_scrollbar = tk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        main_canvas.configure(yscrollcommand=main_scrollbar.set)
        main_scrollbar.pack(side="right", fill="y")
        main_canvas.pack(side="left", fill="both", expand=True)

        self.scrollable_frame = tk.Frame(main_canvas, bg="#e6f2ff")
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        # ---------------- Username Frame ----------------
        frame = tk.LabelFrame(self.scrollable_frame, text="Player Info", font=("Arial", 16, "bold"),
                              padx=20, pady=20, bg="#e6f2ff", fg="#003366", bd=5)
        frame.pack(pady=15, padx=20, fill="x")
        tk.Label(frame, text="Enter Username:", font=("Arial", 16, "bold"), bg="#e6f2ff").pack(side=tk.LEFT, padx=10)
        self.username_entry = tk.Entry(frame, font=("Arial", 16))
        self.username_entry.pack(side=tk.LEFT, padx=10)
        self.username_entry.focus()
        tk.Button(frame, text="Join Game", font=("Arial", 14, "bold"),
                  bg="#4CAF50", fg="white", command=self.submit_username).pack(side=tk.LEFT, padx=10)

        # ---------------- Status / Leaderboard ----------------
        frame2 = tk.LabelFrame(self.scrollable_frame, text="Status & Leaderboard", font=("Arial", 16, "bold"),
                               padx=20, pady=20, bg="#e6f2ff", fg="#003366", bd=5)
        frame2.pack(pady=15, padx=20, fill="x")

        self.status_label = tk.Label(frame2, text="Enter username to join", font=("Arial", 14), bg="#e6f2ff")
        self.status_label.pack(pady=10)

        columns = ("Rank", "Username", "Score")
        self.leaderboard_tree = ttk.Treeview(frame2, columns=columns, show="headings", height=5)
        for col in columns:
            self.leaderboard_tree.heading(col, text=col)
            self.leaderboard_tree.column(col, anchor="center", width=120)
        self.leaderboard_tree.pack(pady=10)

        # ---------------- Tic-Tac-Toe Board ----------------
        self.board_frame = tk.LabelFrame(self.scrollable_frame, text="Tic-Tac-Toe Board", font=("Arial", 16, "bold"),
                                         padx=10, pady=10, bg="#e6f2ff", fg="#003366", bd=5)
        self.board_frame.pack(pady=15)
        self.board_buttons = []
        for i in range(3):
            row = []
            for j in range(3):
                b = tk.Button(self.board_frame, text="", font=("Arial", 36, "bold"),
                              width=5, height=2, bg="white",
                              command=lambda i=i, j=j: self.make_move(i, j))
                b.grid(row=i, column=j, padx=5, pady=5)
                row.append(b)
            self.board_buttons.append(row)

        tk.Button(self.scrollable_frame, text="Quit Game", font=("Arial", 14, "bold"),
                  bg="#f44336", fg="white", command=self.quit_game).pack(pady=10)

        # Bind scroll
        self.scrollable_frame.bind("<Enter>", lambda e: main_canvas.bind_all("<MouseWheel>", lambda e2: main_canvas.yview_scroll(-1*int(e2.delta/120), "units")))
        self.scrollable_frame.bind("<Leave>", lambda e: main_canvas.unbind_all("<MouseWheel>"))

    # ---------------- Networking ----------------
    def submit_username(self):
        if self.username:
            messagebox.showwarning("Cannot change username", "You cannot change username mid-game!")
            return
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showwarning("Input Error", "Username cannot be empty")
            return
        self.username = username
        self.send({'type': 'join', 'username': username})
        self.status_label.config(text="Waiting for opponent...")

    def send(self, msg):
        try:
            self.sock.sendall(pickle.dumps(msg))
        except:
            messagebox.showerror("Error", "Lost connection to server")

    def listen_server(self):
        while True:
            try:
                data = self.sock.recv(4096)
                if not data:
                    break
                msg = pickle.loads(data)
                self.handle_server_message(msg)
            except:
                break

    # ---------------- Handle Messages ----------------
    def handle_server_message(self, msg):
        if msg['type'] == 'username_error':
            messagebox.showerror("Username Error", msg['message'])
            self.username_entry.delete(0, tk.END)
            self.username = None
        elif msg['type'] == 'leaderboard':
            for row in self.leaderboard_tree.get_children():
                self.leaderboard_tree.delete(row)
            for idx, (username, score) in enumerate(msg['data'], start=1):
                self.leaderboard_tree.insert("", "end", values=(idx, username, score))
        elif msg['type'] in ('start_game', 'new_opponent'):
            # Reset board
            self.board_state = [["" for _ in range(3)] for _ in range(3)]
            for i in range(3):
                for j in range(3):
                    self.board_buttons[i][j]["text"] = ""

            # Show last winner first if exists
            if self.last_winner:
                if self.last_winner == "draw":
                    messagebox.showinfo("Game Over", "It's a draw!")
                else:
                    messagebox.showinfo("Game Over", f"{self.last_winner} won!")
                self.last_winner = None

            # Assign new opponent
            self.opponent = msg['opponent']
            self.is_my_turn = msg['your_turn']
            self.game_active = True
            first_turn = "You go first!" if self.is_my_turn else f"{self.opponent} goes first!"
            messagebox.showinfo("New Game", f"You are playing against {self.opponent}.\n{first_turn}")
            self.status_label.config(text=f"Game started vs {self.opponent}")
            self.winner_shown = False

        elif msg['type'] == 'move':
            i, j = msg['i'], msg['j']
            self.board_buttons[i][j]["text"] = "O"  # Opponent is always "O"
            self.board_state[i][j] = "O"
            self.is_my_turn = True
            self.status_label.config(text="Your turn!")
            self.check_winner_or_draw()

    # ---------------- Game Logic ----------------
    def make_move(self, i, j):
        if not self.game_active or not self.is_my_turn or self.board_buttons[i][j]["text"]:
            return
        self.board_buttons[i][j]["text"] = "X"
        self.board_state[i][j] = "X"
        self.is_my_turn = False
        self.status_label.config(text=f"Waiting for {self.opponent}'s move...")
        self.send({'type': 'move', 'username': self.username, 'opponent': self.opponent, 'i': i, 'j': j})
        self.check_winner_or_draw()

    def check_winner_or_draw(self):
        if self.winner_shown:
            return
        b = self.board_state
        lines = b + [list(x) for x in zip(*b)]  # rows + cols
        lines.append([b[i][i] for i in range(3)])  # main diag
        lines.append([b[i][2-i] for i in range(3)])  # anti diag

        winner = None
        for line in lines:
            if line[0] != "" and line[0] == line[1] == line[2]:
                winner = self.username if line[0] == "X" else self.opponent

        if not winner and all(b[i][j] != "" for i in range(3) for j in range(3)):
            winner = "draw"

        if winner:
            self.last_winner = winner
            self.send({'type': 'result', 'username': self.username,
                       'opponent': self.opponent,
                       'winner': winner,
                       'score': 1 if winner == self.username else 0})
            self.send({'type': 'game_over', 'winner': winner})
            # Clear board visually
            self.board_state = [["" for _ in range(3)] for _ in range(3)]
            for i in range(3):
                for j in range(3):
                    self.board_buttons[i][j]["text"] = ""
            self.send({'type': 'ready_for_next', 'username': self.username})
            self.winner_shown = True

    # ---------------- Quit ----------------
    def quit_game(self):
        if self.username:
            self.send({'type': 'quit', 'username': self.username})
        if self.sock:
            self.sock.close()
        self.root.destroy()


if __name__ == "__main__":
    ClientApp()