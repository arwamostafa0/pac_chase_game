"""
The Maze class parses the text layout into sets, builds the list of walkable cells and pre-computes the BFS distance between every pair of cells.
"""
from collections import deque
from settings import DIRS,MAZE
# Time-Space Trade-off:
# We spend more time and memory during initialization
# to retrieve shortest-path distances faster during gameplay.
class Maze:
    def __init__(self,rows=MAZE):
        self.rows=len(rows) #15
        self.cols=len(rows[0]) #21
        self.walls=set() #locations of all walls
        self.all_dots=set() #locations of all dots
        self.all_pellets=set() #locations of all power pellets
        self.ghost_starts=[]
        self.player_start=(1,1) #defult if P doesnt exist
        self.cells = []
        for r,row in enumerate(rows):
            for c,ch in enumerate(row):
                cell=(c,r)
                if ch=='#':
                    self.walls.add(cell)
                elif ch=='.':
                    self.all_dots.add(cell)
                    self.cells.append(cell)
                elif ch=='o':
                    self.all_pellets.add(cell)
                    self.cells.append(cell)
                elif ch=='P':
                    self.player_start=cell
                    self.cells.append(cell)
                elif ch=='G':
                    self.ghost_starts.append(cell)
                    self.cells.append(cell)
        self.dist={}
        for cell in self.cells:
            self.dist[cell]=self.bfs(cell)
        self.reset()

    def reset(self):
        """Refill the dots and pellets (start of every level)."""
        self.dots=set(self.all_dots) #make a copy from the original one to have diffrent memory location so the original one wont be affected
        self.pellets=set(self.all_pellets)

    def neighbors(self,cell):
        """Walkable cells next to `cell` (inside the grid, not a wall)."""
        c,r=cell #unpacking 
        result=[]
        for dc,dr in DIRS.values():
            nb=(c+dc,r+dr)
            if 0<=nb[0]<self.cols and 0<=nb[1]<self.rows and nb not in self.walls:
                result.append(nb)
        return result

    def bfs(self,start):
        """Returns a dictionary containing the shortest distance from start to each reachable cell."""        
        dist={start:0}
        queue=deque([start])
        while queue:
            cur=queue.popleft()
            for nb in self.neighbors(cur):
                if nb not in dist:
                    dist[nb]=dist[cur]+1
                    queue.append(nb)
        return dist