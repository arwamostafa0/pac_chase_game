# Pac-Chase

**A Pac-Man-style maze game where every ghost thinks differently.**
Built in Python with Tkinter. Three ghosts, three AI strategies: A* pursuit, A* ambush and Minimax with alpha-beta pruning.

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-blue)
![AI](https://img.shields.io/badge/AI-BFS%20%7C%20A*%20%7C%20Minimax-orange)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

<p align="center">
  <img src="docs/gameplay.png" alt="Pac-Chase gameplay" width="520">
</p>

---

## Table of contents

1. [Overview](#overview)
2. [Screenshots](#screenshots)
3. [Features](#features)
4. [Getting started](#getting-started)
5. [How to play](#how-to-play)
6. [The three ghosts](#the-three-ghosts)
7. [How the AI works](#how-the-ai-works)
8. [Project structure](#project-structure)
9. [Architecture](#architecture)
10. [The game loop](#the-game-loop)
11. [Configuration](#configuration)
12. [Performance](#performance)
14. [Limitations and future work](#limitations-and-future-work)
15. [Team](#team)
---

## Overview

Pac-Chase is a single-player maze-chase game. You steer a yellow character around a maze, eating dots, while three ghosts hunt you. The project was built as a university software and algorithms project, and its goal is to show how **different algorithms create different opponent behavior** inside the same maze.

- The maze is treated as a **graph**: 145 walkable cells connected to their neighbors.
- At start-up the game runs **breadth-first search (BFS)** from every cell and stores the shortest distance between every pair of cells. Afterwards a distance is a single dictionary lookup.
- **Blinky** and **Pinky** use **A\*** with a Manhattan heuristic, but aim at different targets.
- **Inky** uses **depth-limited Minimax with alpha-beta pruning** to plan several moves ahead.
- When a power pellet is eaten, all ghosts switch to the same **frightened** behavior and flee using the BFS table.

The code is split into small modules with a clear contract, so each part can be read, tested and explained on its own. The game logic never draws, and the GUI never changes the game state.

## Screenshots

| Start screen | Hunting | Power pellet eaten |
|---|---|---|
| <img src="docs/start-screen.png" width="260" alt="Start screen"> | <img src="docs/gameplay.png" width="260" alt="Gameplay"> | <img src="docs/scared-mode.png" width="260" alt="Scared mode"> |

## Features

- Grid-based maze of 21 x 15 cells with 137 dots and 4 power pellets
- Three ghosts with three different decision strategies
- Frightened mode: ghosts turn blue, slow down, flee, and can be eaten for points
- Three lives, scoring, and levels that make the ghosts faster
- Buffered turns: press a direction early and Pac-Man turns at the first opening
- Pause, restart and on-screen messages
- Animated mouth, blinking ghosts near the end of frightened mode, live HUD
- **Standard library only**: no packages to install
- 60 automated tests and a regression script that compares the modular game with the original single-file version

## Getting started

### Requirements

- Python 3.8 or newer (developed and tested with Python 3.12)
- Tkinter (included with the standard Python installers for Windows and macOS)

On Debian or Ubuntu, Tkinter is a separate package:

```bash
sudo apt install python3-tk
```

### Run the game

```bash
git clone https://github.com/arwamostafa0/pac-chase.git
cd pac-chase
python main.py
```

On some systems the command is `python3 main.py`.

## How to play

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Move (and start the game from the start screen) |
| `SPACE` | Start or continue, and restart after game over |
| `P` | Pause or resume |

**Rules**

- Eat every dot and pellet to clear the level.
- Touching a normal ghost costs a life. You start with 3 lives. Dots stay eaten after you lose a life.
- Eating a power pellet makes all ghosts flee for about 6 seconds. Touch a frightened ghost to eat it.
- Each new level makes the ghosts faster.

**Scoring**

| Event | Points |
|---|---|
| Dot | 10 |
| Power pellet | 50 |
| Frightened ghost | 200 |
| Level cleared | 500 |

**Timing**

| Thing | Speed |
|---|---|
| Frame | 40 ms (25 frames per second) |
| Player | one cell every 4 frames (160 ms) |
| Ghosts, level 1 | one cell every 5 frames (200 ms) |
| Ghosts, level 2 | every 4 frames |
| Ghosts, level 3 and up | every 3 frames (faster than the player) |
| Frightened ghosts | every 7 frames |
| Ghost release | Blinky immediately, Pinky after 60 frames, Inky after 120 frames |

## The three ghosts

| Ghost | Colour | Algorithm | Aims at | Looks ahead | Personality |
|---|---|---|---|---|---|
| **Blinky** | Red | A\* | Your cell right now | None | Relentless and direct |
| **Pinky** | Pink | A\* | Up to 4 cells ahead of you, stopping at the first wall | A simple prediction rule | Ambusher |
| **Inky** | Cyan | Minimax with alpha-beta, depth 6 | The move that is best against your best reply | 3 ghost moves and 3 player moves | Planner |
| **Frightened** (all) | Blue | Greedy lookup in the BFS table | The neighbor farthest from you | One step | Panicked |

Blinky and Pinky share the same A\* code. The only difference is the target, which is enough to give them different personalities.

## How the AI works

### BFS: the shared map (`maze.py`)

The maze is a graph. `Maze.bfs(start)` returns the shortest number of steps from one cell to every other cell, and the constructor runs it from every walkable cell: **145 cells, 21,025 distances, about 17 ms**. After that, `maze.dist[a][b]` answers "how far is b from a?" in constant time. Inky's evaluation function and the frightened ghosts both rely on it.

### A\* (`pathfinding.py`)

`astar(maze, start, goal)` keeps a priority queue (`heapq`) ordered by `f = g + h`:

- `g` is the number of steps taken so far.
- `h` is the **Manhattan distance** `|dx| + |dy|` to the goal. It ignores walls, so it never overestimates on a 4-direction grid. That guarantees the shortest path.

Only the first step of the path is used, and the path is recomputed on every move. Pinky's target comes from `ambush_target`, which walks up to 4 cells in the player's direction and stops before a wall, so the target is always reachable within 4 steps.

### Minimax with alpha-beta (`minimax_ai.py`)

Inky imagines the next six plies: three of his moves and three of the player's, taking turns.

- The ghost is **MAX**: it wants a high score.
- The player is **MIN**: it wants a low score.
- Leaf score: `-distance(ghost, player)`, so closer is better.
- A capture scores `1000 + depth`, so sooner is better.
- **Alpha-beta pruning** skips branches that cannot change the decision.
- Moves with equal value are chosen at random.

```python
def minimax(maze, ghost, player, depth, alpha, beta, ghost_turn):
    if ghost == player:
        return 1000 + depth
    if depth == 0:
        return -maze.dist[ghost][player]
    if ghost_turn:                                   # MAX
        best = float("-inf")
        for nb in maze.neighbors(ghost):
            best = max(best, minimax(maze, nb, player, depth - 1, alpha, beta, False))
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    best = float("inf")                              # MIN
    for nb in maze.neighbors(player):
        best = min(best, minimax(maze, ghost, nb, depth - 1, alpha, beta, True))
        beta = min(beta, best)
        if beta <= alpha:
            break
    return best
```

### Frightened ghosts (`ghosts.py`)

`flee_move` looks at the neighbors of the ghost and picks the one with the largest BFS distance from the player (random among ties).

### How the algorithms relate

| Algorithm | Kind | Role in the game |
|---|---|---|
| BFS | Uninformed search | Builds the all-pairs distance table once |
| A\* | Informed search | Finds the shortest path to a target (Blinky, Pinky) |
| Minimax and alpha-beta | Adversarial search | Plans against the player's best reply (Inky), scored with the BFS table |

### Complexity (measured on this maze)

| Algorithm | Time | Space | Measured |
|---|---|---|---|
| BFS, all pairs | O(V (V + E)) | O(V^2) | about 17 ms once, 21,025 entries |
| A\* | O(E log V) worst case | O(V) | about 27 cells examined on average (maze has 145) |
| Minimax, depth 6 | O(b^d) worst case | O(d) plus the BFS table | about 222 positions without pruning, about 127 with alpha-beta, about 0.09 ms per decision |
| Frightened flee | O(neighbors) | O(1) | negligible |

`V` is the number of walkable cells (145), `E` the number of corridors (158), `b` the branching factor (about 2.2 on this maze) and `d` the depth (6).

## Project structure

```
pac-chase/
├── main.py                    # Entry point: window, key binding, 40 ms loop
├── settings.py                # Constants, maze layout, directions, keys, colours
├── maze.py                    # Maze class: parsing, neighbors, BFS distance table
├── pathfinding.py             # A*, Pinky's ambush target, Blinky and Pinky moves
├── minimax_ai.py              # Minimax with alpha-beta, Inky's move
├── ghosts.py                  # Ghost class, frightened mode, move dispatch, ghost timing
├── game.py                    # Game rules and state (no drawing)
├── gui.py                     # Tkinter view (drawing only)
├── pac_chase_original.py      # The original single-file version, kept as a reference
├── regression_vs_original.py  # Replays the same inputs on both versions
└── docs/                      # Screenshots
```

| File | Responsibility |
|---|---|
| `settings.py` | Every tunable constant in one place |
| `maze.py` | `Maze`: walls, dots, pellets, walkable cells, `neighbors()`, `bfs()`, `dist` |
| `pathfinding.py` | `astar`, `ambush_target`, `chase_move`, `ambush_move` |
| `minimax_ai.py` | `minimax`, `minimax_move` |
| `ghosts.py` | `Ghost`, `create_ghosts`, `flee_move`, `choose_move`, `move_ghosts` |
| `game.py` | `Game`: state machine, player movement, eating, collisions, lives, levels, `step()` |
| `gui.py` | `GameView`: canvas, HUD, sprites, `render()` |
| `main.py` | `main()`: connects `Game` and `GameView` and runs the loop |

## Architecture

```mermaid
flowchart LR
    settings --> maze
    maze --> pathfinding
    maze --> minimax_ai
    pathfinding --> ghosts
    minimax_ai --> ghosts
    maze --> game
    ghosts --> game
    settings --> gui
    game --> main
    gui --> main
```

- Imports only flow in one direction, so there are no circular imports.
- `game.py` holds all the rules and never touches the canvas.
- `gui.py` only reads the `Game` object and draws it.
- `main.py` is the only place where the two meet.

The `Game` object exposes these attributes to the view: `maze`, `ghosts`, `player`, `dir`, `next_dir`, `face`, `mouth`, `score`, `lives`, `level`, `ticks`, `scared_left`, `state` and `message`. `state` is one of `ready`, `playing`, `paused` or `over`.

## The game loop

`main.py` runs one frame every 40 ms:

```python
def loop():
    game.step()          # one frame of game logic
    view.render()        # draw the current state
    root.after(TICK_MS, loop)
```

Inside `Game.step()`, and only while the state is `playing`:

1. Count the tick.
2. Every 4th tick, move the player and eat, then check collisions.
3. Move every ghost that is released and due to move, checking collisions after each ghost.
4. Count down the frightened timer.

Collisions are a same-cell test. Because moves happen one after another, a ghost and the player can never pass through each other.

## Configuration

Change the game by editing `settings.py`:

| Constant | Default | Meaning |
|---|---|---|
| `TICK_MS` | 40 | Frame duration in milliseconds |
| `PLAYER_DELAY` | 4 | Player moves every N frames |
| `GHOST_DELAY` | 5 | Ghost speed at level 1, in frames per move |
| `SCARED_DELAY` | 7 | Frightened ghost speed |
| `SCARED_TICKS` | 150 | Frightened duration (150 frames is 6 seconds) |
| `START_LIVES` | 3 | Lives at the start |
| `MINIMAX_DEPTH` | 6 | Plies Inky searches |
| `MAZE` | 21 x 15 grid | `#` wall, `.` dot, `o` pellet, `P` player start, `G` ghost start |

You can design your own maze by editing `MAZE`. It needs one `P`, three `G` cells, and every open cell must be reachable.


## Performance

Measured while developing (your numbers will differ by machine):

| Measurement | Result |
|---|---|
| Building the BFS table (145 x 145 distances) | about 17 ms, once at start-up |
| Game logic per frame, ghosts included | about 0.011 ms on average, about 1 ms at worst |
| One Minimax decision, depth 6 | about 0.09 ms on average |
| One Minimax decision, depth 12 | about 3 ms on average |
| Frame budget | 40 ms |

The AI uses a tiny fraction of the frame, so `MINIMAX_DEPTH` can be raised well beyond 6 without slowing the game.

## Limitations and future work

- Inky assumes the player flees perfectly and ignores dots and the other ghosts. Far from the player many of his moves tie, so he chooses randomly.
- Frightened ghosts look only one step ahead and can walk into the two dead ends of the maze.
- The ghost house has no door.
- From level 3 the ghosts are faster than the player, and the speed does not increase further.
- A\* is not strictly needed here, because the BFS table already holds exact distances. It is kept to demonstrate informed search and to generalize to larger mazes. Using the BFS distance as the heuristic would make it examine fewer cells.
- The BFS table grows with the square of the number of cells, which is fine for 145 cells but not for very large mazes.
- There is no sound and no persistent high score.

Ideas: a ghost-house door, look-ahead for frightened ghosts, move ordering and iterative deepening for Minimax, a high-score file, sound effects and more mazes.

## Team

| Member | Role | Files |
|---|---|---|
| [Arwa] | Foundation, BFS and integration lead | `settings.py`, `maze.py`, `main.py` |
| [Hala] | Pathfinding (A\*) | `pathfinding.py` |
| [AhmedGamal] | Adversarial AI (Minimax) | `minimax_ai.py` |
| [Osama] | Ghost behavior | `ghosts.py` |
| [AhmedNabil] | Game engine and rules | `game.py` |
| [Jomana] | GUI and presentation design | `gui.py` |