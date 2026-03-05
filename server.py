import socket
import threading
import pickle
import random
from skiplist import SkipList

# ================= CONFIG =================
HOST = '0.0.0.0'
PORT = 55555
# =========================================

players = {}  # username -> {'score', 'conn', 'addr', 'waiting', 'last_opponent'}
leaderboard = SkipList()
lock = threading.Lock()


def broadcast(message):
    """Send message to all connected clients."""
    with lock:
        to_remove = []
        for username, data in players.items():
            try:
                data['conn'].sendall(pickle.dumps(message))
            except:
                to_remove.append(username)
        for user in to_remove:
            del players[user]


def assign_game(p1, p2):
    """Assign a game between two players and notify them."""
    players[p1]['waiting'] = False
    players[p2]['waiting'] = False
    players[p1]['last_opponent'] = p2
    players[p2]['last_opponent'] = p1

    starter = random.choice([p1, p2])
    for player, opponent in [(p1, p2), (p2, p1)]:
        try:
            players[player]['conn'].sendall(pickle.dumps({
                'type': 'new_opponent',
                'opponent': opponent,
                'your_turn': starter == player
            }))
        except:
            players[p1]['waiting'] = True
            players[p2]['waiting'] = True


def pair_players():
    """Pair waiting players intelligently."""
    with lock:
        waiting = [u for u, d in players.items() if d.get('waiting', True)]
        paired = set()

        for i in range(len(waiting)):
            p1 = waiting[i]
            if p1 in paired:
                continue
            for j in range(i + 1, len(waiting)):
                p2 = waiting[j]
                if p2 in paired:
                    continue
                if players[p1].get('last_opponent') != p2 and players[p2].get('last_opponent') != p1:
                    assign_game(p1, p2)
                    paired.add(p1)
                    paired.add(p2)
                    break
            else:
                for j in range(i + 1, len(waiting)):
                    p2 = waiting[j]
                    if p2 not in paired:
                        assign_game(p1, p2)
                        paired.add(p1)
                        paired.add(p2)
                        break


def handle_client(conn, addr):
    disconnected_user = None
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            msg = pickle.loads(data)

            if msg['type'] == 'join':
                username = msg['username']
                with lock:
                    if username in players:
                        conn.sendall(pickle.dumps({
                            'type': 'username_error',
                            'message': f"Username '{username}' is already taken!"
                        }))
                        continue
                    players[username] = {
                        'score': 0,
                        'conn': conn,
                        'addr': addr,
                        'waiting': True,
                        'last_opponent': None
                    }
                    leaderboard.insert(0, username)
                broadcast({'type': 'leaderboard', 'data': leaderboard.to_list()})
                pair_players()

            elif msg['type'] == 'quit':
                username = msg['username']
                with lock:
                    if username in players:
                        del players[username]
                broadcast({'type': 'leaderboard', 'data': leaderboard.to_list()})
                pair_players()

            elif msg['type'] == 'move':
                opponent = msg['opponent']
                if opponent in players:
                    try:
                        players[opponent]['conn'].sendall(pickle.dumps(msg))
                    except:
                        pass

            elif msg['type'] == 'result':
                username = msg['username']
                score_delta = msg['score']
                with lock:
                    if username not in players:
                        continue
                    players[username]['score'] += score_delta
                    leaderboard.insert(players[username]['score'], username)
                broadcast({'type': 'leaderboard', 'data': leaderboard.to_list()})

                # After a game ends, mark both waiting
                if username in players:
                    players[username]['waiting'] = True
                opponent = msg.get('opponent')
                if opponent in players:
                    players[opponent]['waiting'] = True
                pair_players()

    except Exception as e:
        print(f"Error handling {addr}: {e}")

    finally:
        with lock:
            for user, data in list(players.items()):
                if data['conn'] == conn:
                    disconnected_user = user
                    del players[user]
                    break
            if disconnected_user:
                print(f"{disconnected_user} disconnected.")
                broadcast({'type': 'leaderboard', 'data': leaderboard.to_list()})
                pair_players()
        conn.close()


def start_server():
    """Start the Tic-Tac-Toe game server."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        try:
            temp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            temp_sock.connect(("8.8.8.8", 80))
            server_ip = temp_sock.getsockname()[0]
            temp_sock.close()
        except:
            server_ip = socket.gethostbyname(socket.gethostname())

        print(f"Server listening on {server_ip}:{PORT}")

        while True:
            conn, addr = s.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    start_server()