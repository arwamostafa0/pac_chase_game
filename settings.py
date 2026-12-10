"""
Every constant shared by the project lives here: timing, game rules, the maze layout, direction vectors,key bindings and the colour palette.
Cells are always (col, row), so x comes first. 
"""
# ---------- Display ----------
CELL=32 #pixels
HUD=60 #Heads-up display (score,level,lives)

# ---------- Timing (one tick = one frame) ----------
TICK_MS = 40 #25 updates per sec
PLAYER_DELAY = 4 #player moves each 4*40=160ms
GHOST_DELAY = 5 #faster each level
SCARED_DELAY = 7
SCARED_TICKS = 150 #time of power pellet 150*40=6s

# ---------- Rules ----------
START_LIVES = 3
MINIMAX_DEPTH = 6 #3 ghost moves + 3 player moves

# ---------- Maze ----------
# # -> wall | . -> dot | o -> power pellet | P -> player start | G -> ghost start
MAZE = [
    "#####################",
    "#o........#........o#",
    "#.###.###.#.###.###.#",
    "#...................#",
    "#.###.#.#####.#.###.#",
    "#.....#...#...#.....#",
    "#####.###.#.###.#####",
    "#####.#.G.G.G.#.#####",
    "#####.#.#####.#.#####",
    "#.....#...#...#.....#",
    "#.###.###.#.###.###.#",
    "#o..#.....#.....#..o#",
    "#.###.#.#####.#.###.#",
    "#........P..........#",
    "#####################",
] #list of strings, each string is a row and each char is a cell
ROWS, COLS = len(MAZE), len(MAZE[0])

# ---------- Directions and Keys ----------
# (dcol, drow)
# Screen coordinates: x increases to the right, y increases downward.
DIRS={"up": (0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}

KEYMAP = {
    "up": "up",
    "w": "up",
    "down": "down",
    "s": "down",
    "left": "left",
    "a": "left",
    "right": "right",
    "d": "right"
}

# ---------- Colours ----------
#for gui
BG = "#0b1020" #background
WALL_LINE = "#2563eb" 
WALL_FILL = "#111c44"
DOT_COLOR = "#fde68a"
PAC_COLOR = "#facc15"
SCARED_COLOR = "#3b82f6"
FG = "#e2e8f0" #foreground