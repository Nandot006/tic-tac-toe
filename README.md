# SkipList Tic-Tac-Toe Game

A multiplayer Tic-Tac-Toe game where players connect via a server and compete against each other. The server uses a **Skip List** data structure to efficiently maintain and manage a real-time leaderboard sorted by scores.

## Features

- **Multiplayer Gameplay**: Multiple clients connect to a central server and are paired up for games
- **Real-time Leaderboard**: Uses Skip List data structure for efficient score management
- **GUI Client**: A user-friendly Tkinter-based graphical interface
- **Networking**: TCP socket-based communication using pickle serialization
- **Game Pairing Logic**: Intelligent player pairing to avoid rematches

## Project Structure


├── client.py          # GUI client application
├── server.py          # Multiplayer game server
├── skiplist.py        # Skip List data structure implementation
├── requirements.txt   # Project dependencies
├── .gitignore         # Git ignore rules
└── README.md          # This file


## Requirements

- **Python 3.7 or higher**
- **tkinter** (comes bundled with Python)
- Standard library modules: `socket`, `threading`, `pickle`, `random`

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd SkipListGame
```

2. No external dependencies to install (uses Python standard library only)

## Usage

### Running the Server

Start the game server first:

```bash
python server.py
```

The server will:
- Listen on `0.0.0.0:55555`
- Automatically detect its IP address
- Print the IP and port to connect to

Example output:
```
Server listening on 192.168.1.100:55555
```

### Running the Client

In another terminal (or on another machine), run:

```bash
python client.py
```

Or configure the server address via environment variable:

```bash
# Windows PowerShell
$env:SKIP_LIST_SERVER = "192.168.1.100"
$env:SKIP_LIST_PORT = "55555"
python client.py

# Linux/Mac
export SKIP_LIST_SERVER="192.168.1.100"
export SKIP_LIST_PORT="55555"
python client.py
```

### Gameplay

1. Enter a unique username when prompted
2. Click "Join Game" to enter the matchmaking queue
3. The server automatically pairs you with another waiting player
4. Take turns marking cells on the 3x3 Tic-Tac-Toe board
5. First player to get 3 in a row wins and gains 1 point
6. Leaderboard displays all players ranked by score

## How It Works

### Client
- Establishes TCP connection to the server
- Sends username and game moves
- Receives board updates and opponent moves
- Displays a real-time leaderboard
- Handles game logic validation and UI updates

### Server
- Maintains active player connections
- Implements game pairing algorithm
- Forwards moves between matched players
- Updates and broadcasts the leaderboard
- Uses Skip List for O(log n) score insertions and lookups

### Skip List Data Structure
- **MAX_LEVEL**: 6
- **P (Promotion Probability)**: 0.5
- Automatically handles score updates for players
- Maintains sorted order by score (descending)
- Efficient leaderboard queries and updates

## Game Rules

- Standard Tic-Tac-Toe rules
- Players alternate turns (X for client, O for opponent)
- First to get 3 in a row wins
- No draws in score calculation (players only gain points for wins)

## Architecture

```
┌─────────────┐
│   Client 1  │
│  (Tkinter)  │
└──────┬──────┘
       │
       │ TCP Socket
       │ (Port 55555)
       │
┌──────▼──────────────────┐
│   Game Server           │
│ ┌──────────────────┐    │
│ │   SkipList       │    │
│ │   Leaderboard    │    │
│ └──────────────────┘    │
│ ┌──────────────────┐    │
│ │ Player Manager   │    │
│ └──────────────────┘    │
└──────┬──────────────────┘
       │
       │ TCP Socket
       │
┌──────▼──────┐
│   Client 2  │
│  (Tkinter)  │
└─────────────┘
```

## Development Notes

- The project uses socket programming for client-server communication
- Messages are serialized using Python's `pickle` module
- Thread safety is maintained with locks for shared data structures
- The Skip List ensures efficient leaderboard operations

## Future Enhancements

- [ ] Persistent player statistics (database)
- [ ] User authentication and login
- [ ] ELO rating system
- [ ] Chat functionality between players
- [ ] Game history and replay functionality
- [ ] Web-based client interface

## License

This project is provided as-is for educational purposes.

## Author

Created for DSA coursework (23CSE203)
