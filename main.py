import tkinter as tk
import game_logic

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Aim Trainer")
    root.geometry("750x650")
    
    # Initialize the game
    app = game_logic.AimGame(root)
    
    root.mainloop()