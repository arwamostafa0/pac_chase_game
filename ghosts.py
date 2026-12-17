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
        self.flee_target = None


    def respawn(self, release, eaten=False): 
        self.pos = self.start
        self.scared = False
        self.release = release
        self.eaten = eaten
        self.flee_target = None


def create_ghosts(maze): 
    starts = maze.ghost_starts
    return [
        Ghost("Blinky", "#ef4444", "chase", starts[0], 0),
        Ghost("Pinky", "#f472b6", "ambush", starts[1], 60),
        Ghost("Inky", "#22d3ee", "minimax", starts[2], 120),
    ]

def flee_move(ghost, game):
    maze = game.maze
    player = game.player

    # Choose a new target if needed
    if ghost.flee_target is None or ghost.pos == ghost.flee_target:

        best_distance = -1
        best_target = ghost.pos

        for cell in maze.dist:
            if cell == ghost.pos or cell == player:
                continue

            distance = maze.dist[player][cell]

            if distance > best_distance:
                best_distance = distance
                best_target = cell

        ghost.flee_target = best_target

    # Move toward the target using A*
    return chase_move(maze, ghost.pos, ghost.flee_target)

def choose_move(ghost, game): # Selects the next ghost position based on its AI strategy.Return cell -> tuple
    maze = game.maze
    player = game.player

    if ghost.scared:
        return flee_move(ghost,game)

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

        if game.scared_left > 0:
            g.scared = True

        if g.scared:
            delay = SCARED_DELAY
        else:
            delay = game.ghost_delay

        if game.ticks % delay:
            continue

        g.eaten = False
        new_pos = choose_move(g, game)

        g.pos = new_pos
        game.check_collisions()

        if game.state != "playing":
            return













