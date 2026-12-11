"""
game.py  (Member 5)
Game rules and state.
"""
from settings import (DIRS, GHOST_DELAY, KEYMAP, PLAYER_DELAY,
                      SCARED_TICKS, START_LIVES)
from maze import Maze
from ghosts import create_ghosts, move_ghosts


class Game:
    def __init__(self):
        self.maze = Maze()
        self.ghosts = create_ghosts(self.maze)
        self.state = "ready"
        self.message = ""
        self.new_game()

    # ----- game management -----
    def new_game(self):
        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        self.start_level()

    def start_level(self):
        self.maze.reset()
        self.reset_positions()
        self.state = "ready"
        self.message = f"LEVEL {self.level}\nPress SPACE or an arrow key to start"

    def reset_positions(self):
        self.player = self.maze.player_start
        self.dir = None
        self.next_dir = None
        self.face = "right"
        self.mouth = True
        self.ticks = 0
        self.scared_left = 0
        for i, g in enumerate(self.ghosts): #i=0; for g in self.ghosts:;g.respawn( i * 60) i+=1
            g.respawn(i * 60)

    @property
    def ghost_delay(self): 
        return max(3, GHOST_DELAY + 1 - self.level) 

    # ----- input -----
    def handle_key(self, key):
        """`key` is the Tk keysym in lowercase (up, w, space, p ...)."""
        k = key.lower()
        if k in KEYMAP:
            self.next_dir = KEYMAP[k]
            if self.state == "ready":
                self.resume()
        elif k == "space":
            if self.state == "over": # game over: restart
                self.new_game()
            elif self.state in ("ready", "paused"):# self.state == "ready" or self.state == "paused":
                self.resume()
        elif k == "p":
            if self.state == "playing":
                self.state = "paused"
                self.message = "PAUSED\nPress P or SPACE to continue"
            elif self.state == "paused":
                self.resume()

    def resume(self):
        self.state = "playing"
        self.message = ""

    # ----- player movement -----
    def step_cell(self, cell, direction):
        if direction is None:# direction == None:
            return None
        dc, dr = DIRS[direction]
        nb = (cell[0] + dc, cell[1] + dr)
        if nb in self.maze.walls:
            return None
        else:
            return nb

    def move_player(self):
        nxt = self.step_cell(self.player, self.next_dir)   # try the buffered turn first
        if nxt is not None:
            self.dir = self.next_dir
        else:
            nxt = self.step_cell(self.player, self.dir)    # otherwise keep going
        if nxt is not None:
            self.player = nxt
            self.face = self.dir # GUI to rigth  
            self.mouth = not self.mouth # atomation 
            self.eat()

    def eat(self):
        p = self.player 
        if p in self.maze.dots:
            self.maze.dots.discard(p)
            self.score += 10
        elif p in self.maze.pellets:
            self.maze.pellets.discard(p)
            self.score += 50
            self.scared_left = SCARED_TICKS
            for g in self.ghosts:
                g.scared = True
        if (not self.maze.dots) and (not self.maze.pellets):
            self.level += 1
            self.score += 500
            self.start_level()

    # ----- rules -----
    def check_collisions(self):
        for g in self.ghosts:
            if g.pos != self.player or g.eaten:   # a just-eaten ghost is harmless
                continue
            if g.scared:
                self.score += 200
                g.respawn(self.ticks + 40, eaten=True)
            else:
                self.lose_life()
                return

    def lose_life(self):
        self.lives -= 1
        self.reset_positions()
        if self.lives <= 0:
            self.state = "over"
            self.message = f"GAME OVER\nScore: {self.score}\nPress SPACE to play again"
        else:
            self.state = "ready"
            self.message = "Caught!\nPress SPACE or an arrow key to continue"

    def update_scared(self):
        if self.scared_left > 0:
            self.scared_left -= 1
            if self.scared_left == 0:
                for g in self.ghosts:
                    g.scared = False

    # ----- one frame of logic -----
    def step(self):
        if self.state != "playing":
            return
        self.ticks += 1
        if self.ticks % PLAYER_DELAY == 0:
            self.move_player()
            if self.state == "playing":
                self.check_collisions()
        if self.state == "playing":
            move_ghosts(self)
        if self.state == "playing":
            self.update_scared()
