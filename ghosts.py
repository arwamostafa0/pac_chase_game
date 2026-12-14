import random

from settings import SCARED_DELAY
from pathfinding import chase_move, ambush_move
from minimax_ai import minimax_move

class Ghost:
    def __init__(self, name, color, kind, start, release):
        self.name = name
        self.color = color
        self.kind = kind
        self.start = start
        self.release = release
        self.pos = start
        self.scared = False
        self.eaten = False

    def respawn(self, release, eaten=False): # Resets ghost position and status.
        self.pos = self.start
        self.scared = False
        self.release = release
        self.eaten = eaten

def create_ghosts(maze): # Return List[Ghost]
    starts = maze.ghost_starts
    return [
        Ghost("Blinky", "#ef4444", "chase", starts[0], 0),
        Ghost("Pinky", "#f472b6", "ambush", starts[1], 60),
        Ghost("Inky", "#22d3ee", "minimax", starts[2], 120),
    ]

def flee_move(maze, ghost_pos, player_pos):# Selects a neighboring cell farthest from the player.Return cell->tuple
    options = maze.neighbors(ghost_pos)

    distances = []
    for n in options:
        distances.append(maze.dist[n][player_pos])

    far = max(distances)

    best = []
    for n in options:
        if maze.dist[n][player_pos] == far:
            best.append(n)

    return random.choice(best)

def choose_move(ghost, game): # Selects the next ghost position based on its AI strategy.Return cell -> tuple
    maze = game.maze
    player = game.player

    if ghost.scared:
        return flee_move(maze, ghost.pos, player)

    if ghost.kind == "minimax":
        return minimax_move(maze, ghost.pos, player)

    if ghost.kind == "chase":
        return chase_move(maze, ghost.pos, player)

    return ambush_move(
        maze, ghost.pos, player, game.dir
    )

def move_ghosts(game): # Updates ghost positions
    for g in game.ghosts:
        if game.ticks < g.release:
            continue

        if g.scared:
            delay = SCARED_DELAY
        else:
            delay = game.ghost_delay

        if game.ticks % delay:
            continue

        g.eaten = False
        new_pos = choose_move(g, game)
        if any(o is not g and o.pos == new_pos for o in game.ghosts):
            new_pos = g.pos  # استنى مكانك لو الخلية مشغولة
        g.pos = new_pos

        game.check_collisions()

        if game.state != "playing":
            return













