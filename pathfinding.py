"""
A* search and the two A*-based ghost strategies:
  * Blinky (chase)  : A* straight to the player's current cell.
  * Pinky  (ambush) : A* to a cell up to 4 steps ahead of the player.
"""

import heapq
from settings import DIRS
def astar(maze,start,goal):

    def h(cell):
        return abs(cell[0]-goal[0])+abs(cell[1]-goal[1])  #calculates the heuristic function by manhattan distance

    queue = [(h(start),0,start)] #passing (f,g,cell) to the priority queue

    came_from={} #empty dictionary to keep track of the path
    best_cost={start:0} #storing the best cost of each individual cell g(n)

    while queue:
        f,cost,current_cell = heapq.heappop(queue) #pop the cell that has the lowest f(n) from the priority queue

        if current_cell==goal:
            path=[]

            while current_cell != start:
                path.append(current_cell)
                current_cell = came_from[current_cell]

            return path[::-1] #returning the path from the start cell to end cell 

        if current_cell in best_cost:
            if cost > best_cost[current_cell]:
                continue #if the cost of the current cell is greater than the best cost of that cell, we skip it

        for neighbor in maze.neighbors(current_cell):
            new_cost = cost + 1 #cost of any neighbor is 1 from the current cell

            if neighbor not in best_cost or new_cost < best_cost[neighbor]:
                best_cost[neighbor]= new_cost
                came_from[neighbor]=current_cell

                new_f = new_cost + h(neighbor) #calculating the f(n) for the neighbor cell
                heapq.heappush(queue,(new_f,new_cost,neighbor)) #putting the ceighbor cell in the priority queue as it has a better cost than the previous one


    return[] #returning an empty list if the goal is unreachable               


"""calculates up to 4 cells ahead of pacman position,stopping when reaching a wall
or the edge of the maze. If pacman has no direction, it returns pacman's current position."""

def ambush_target(maze,player_position,player_direction):

    if player_direction == None:
        return player_position  #return pacman's current position & calculate the ambush target according to it

    direction_column, direction_row = DIRS[player_direction]
    target = player_position

    for cell_number in range(1,5):
        next_cell = (player_position[0]+direction_column*cell_number,player_position[1]+direction_row*cell_number)
        #calculate the next cells with respect to pacman's postion and direction, and check if they are reachable or not

        if next_cell not in maze.dist:
            break #if the next cell is not reachable, we break the loop

        target=next_cell

    return target #return the ambush target cell


def chase_move(maze,ghost_position,player_position):
    """Blinky(the red ghost):chase pac-man by calculating the shortest path
    from pac-man's current position then moves one cell in that path and continues as the game continues"""

    path = astar(maze,ghost_position,player_position) #calculating the shortest path from ghost to pac-man

    if path:
        return path[0] #returning the first cell in the path which blinky will move to
    else:
        return ghost_position #if the path is empty, blinky will stay in its current position


def ambush_move(maze,ghost_position,player_position,player_direction):
    """Pinky(the pink ghost): cahse pacman by calculating the ambush target that he can reach in 4 cells
    if there is a path from his place to that target, he will move one cell to ambush pacman,
    if he is satanding on the target he will move one cell towards pac-man's position like Blinky"""
 
    target = ambush_target(maze,player_position,player_direction) #calculating the ambush target cell

    if maze.dist[ghost_position][player_position] <= 4:  # NEW: Pinky is already close
        target = player_position                          # NEW: go straight for Pac-Man

    path = astar(maze,ghost_position,target) #calculating the shortest path from ghost to the target

    if not path and target != player_position:
        path = astar(maze,ghost_position,player_position) # If no path to the ambush target is found and the target is not Pac-Man's position,try to find a path directly to Pac-Man.

    if path:
        return path[0] #returning the first cell in the path which pinky will move to
    else:
        return ghost_position     #pinky will stay in its current position if there is no path to the target or pac-man's position
