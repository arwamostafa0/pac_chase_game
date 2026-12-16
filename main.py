"""
Entry point. Builds the Tk window, the Game (rules) and the GameView (drawing), forwards key presses to the game and runs the 40ms frame loop.
"""
import tkinter as tk
from settings import TICK_MS
from game import Game
from gui import GameView

def main():
    root= tk.Tk() #make the root window
    game=Game()
    view=GameView(root,game)
    root.bind("<KeyPress>",lambda e:game.handle_key(e.keysym.lower())) #event driven

    def loop():
        game.step()
        view.render()
        root.after(TICK_MS,loop) #schedules the next update
    loop()
    root.mainloop()

if __name__=="__main__":
    main()
