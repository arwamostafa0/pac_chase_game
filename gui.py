import tkinter as tk

from settings import (BG, CELL, COLS, DOT_COLOR, FG, HUD, PAC_COLOR, ROWS,
                      SCARED_COLOR, WALL_FILL, WALL_LINE)
class GameView:
     def __init__(self, root, game): #root =window , game=object
        self.root = root
        self.game = game
        root.title("Pac-Man Game")     
        root.resizable(False, False) 
        self.canvas = tk.Canvas(root, width=COLS * CELL, height=HUD + ROWS * CELL,
            bg=BG, highlightthickness=0) #canvas:A drawing area for displaying game elements.
        self.canvas.pack()
        self.dot_items = {}  #(position,id)
        self.ghost_items = {}  #(key:name , value:three ids (Body ID , Eye1 ID , Eye2 ID))
        self._shown_message = None
        self.draw_walls()  
        self.draw_dots()   
        self.create_hud()
        self.create_sprites()
        self.render()

# Converts cell position to pixel coordinates.
     def xy(self, cell):
        x = cell[0] * CELL #cell[0]=col ,cell=32 pixel
        y = HUD + cell[1] * CELL #cell[1]=raw, HUD=60 pixel
        return x, y

     def draw_walls(self):
        for cell in self.game.maze.walls:        # Loops through all wall positions in the maze.
           x, y = self.xy(cell) 
           self.canvas.create_rectangle(  
              x + 1, y + 1, x + CELL - 1, y + CELL - 1,  # (left, top, right, bottom)
            fill=WALL_FILL, outline=WALL_LINE,     #WALL_FILL ,WALL_LINE from settings
              width=2   # border thickness in pixels
        )
           
     def draw_dots(self):
# Delete the old dots/pellets, then redraw everything currently in the maze
        for item in self.dot_items.values():
           self.canvas.delete(item)   
        self.dot_items = {}   #  {cell: id},Clear the dictionary before storing the newly drawn dots and pellets.
        maze = self.game.maze
        for cell in maze.dots:  
            # Draw a small dot and store its Canvas ID using its cell position.
            self.dot_items[cell] = self.draw_circle(cell, radius=2)  
        for cell in maze.pellets:
            self.dot_items[cell] = self.draw_circle(cell, radius=8)
  
  
     def draw_circle(self, cell, radius):
         x, y = self.xy(cell)
         cx = x + CELL // 2 
         cy = y + CELL // 2  # Calculate the center point of the cell.
         return self.canvas.create_oval(
         cx - radius, cy - radius, cx + radius, cy + radius, # (left, top, right, bottom)
         fill=DOT_COLOR, outline="") 


     
     def create_hud(self):
      c = self.canvas
      w = COLS * CELL #weitgh
      self.score_text = c.create_text( 15, 18, anchor="w", fill=FG,
        font=("Consolas", 16, "bold"))# create_text() takes the x and y coordinates, text position, text color, and font settings.)
      self.level_text = c.create_text( w // 2, 18, fill=FG,
        font=("Consolas", 16, "bold"))
      self.lives_text = c.create_text( w - 15, 18, anchor="e", fill=FG,
        font=("Consolas", 16, "bold"))
      legend = [ ("Blinky:A*", "#ef4444"),
                 ("Pinky :A* ambush", "#f472b6"),
                 ("Inky: Minimax", "#22d3ee")]
      step = w / 3  # Width of one column
      x = step / 2  # Center of the first column
      for txt, color in legend:
         c.create_text(x, 42, text=txt, fill=color, font=("Arial", 11, "bold"))
         x += step  # Move to the next column


 # Create Pac-Man and the ghosts on the canvas
     def create_sprites(self):
       c = self.canvas
       self.pac = c.create_arc(0, 0, 10, 10, start=30, extent=300,
        fill=PAC_COLOR, outline="")# Draw Pac-Man as a 300° pie slice (the 60° gap is his mouth); box coords are placeholders updated on move
       for g in self.game.ghosts:
          body = c.create_oval(0, 0, 10, 10, fill=g.color, outline="")
          eye1 = c.create_oval(0, 0, 5, 5, fill="white", outline="")
          eye2 = c.create_oval(0, 0, 5, 5, fill="white", outline="")
          self.ghost_items[g.name] = (body, eye1, eye2)
       cx = COLS * CELL // 2                # center x of the maze (half of its width)
       cy = HUD + ROWS * CELL // 2          # center y: HUD height + half of the maze height
       self.box = c.create_rectangle( cx - 260, cy - 50, cx + 260, cy + 50,
       fill=BG, outline=WALL_LINE, width=3)# Message box: 520px wide ,100px tall 
       self.msg = c.create_text(cx, cy, fill=FG, font=("Arial", 18, "bold"),
        justify="center")
 
 
  # Display a message on the screen
     def show_message(self, text):
      if text:
        state = "normal"    
      else:
       state = "hidden"  
     # Show or hide the message box.
      self.canvas.itemconfig(self.box, state=state)
     # Show or hide the message text and update its content.
      self.canvas.itemconfig(self.msg, state=state, text=text)
     # Bring the message box to the front.
      self.canvas.tag_raise(self.box)
     # Bring the message text to the front of the box.
      self.canvas.tag_raise(self.msg)
     # Store the current message to avoid unnecessary updates.
      self._shown_message = text

 # Keep the dot drawings synchronized with the maze.
     def sync_dots(self):
       maze = self.game.maze
       current = maze.dots.union(maze.pellets)
       if not current <= self.dot_items.keys():
         self.draw_dots()
         return
       for cell in list(self.dot_items):
          if cell not in current:                       # this dot/pellet was eaten
            item_id = self.dot_items.pop(cell)        # remove it from the dictionary and get its canvas id
            self.canvas.delete(item_id)               # remove the circle from the screen
       
     def render(self): 
      game = self.game 
      c= self.canvas
      self.sync_dots()
      x, y = self.xy(game.player)
      # Get the starting angle based on Pac-Man's current direction.
      angles = {"right": 0, "up": 90, "left": 180, "down": 270}
      base = angles[game.face]
      if game.mouth:
       c.itemconfig(self.pac, start=base + 35, extent=290)
      else:
       c.itemconfig(self.pac, start=base, extent=359)
# Move Pac-Man to his current cell, leaving a 4px margin on each side
      c.coords(self.pac, x + 4, y + 4, x + CELL - 4, y + CELL - 4)
      c.tag_raise(self.pac) # Bring Pac-Man to the front of the canvas.
# Ghosts
      for i, g in enumerate(game.ghosts):
       body, eye1, eye2 = self.ghost_items[g.name]
       gx, gy = self.xy(g.pos)
       gx += (i - 1) * 4
       color = g.color
       if g.scared:
         blink = game.scared_left < 40 and (game.scared_left // 5) % 2 == 0
         color = "#f8fafc" if blink else SCARED_COLOR  
      # Update the ghost's body color
       c.itemconfig(body, fill=color)
       c.coords(body, gx + 3, gy + 3, gx + CELL - 3, gy + CELL - 3)
       c.coords(eye1, gx + 9, gy + 10, gx + 14, gy + 16)
       c.coords(eye2, gx + 18, gy + 10, gx + 23, gy + 16)
       c.tag_raise(body)
       c.tag_raise(eye1)
       c.tag_raise(eye2)
  # HUD and message box
      c.itemconfig(self.score_text, text=f"SCORE {game.score}")
      c.itemconfig(self.level_text, text=f"LEVEL {game.level}")
      c.itemconfig(self.lives_text, text=f"LIVES {game.lives}")     
      if game.message != self._shown_message:
         self.show_message(game.message)
      elif game.message:
            c.tag_raise(self.box)
            c.tag_raise(self.msg)
  