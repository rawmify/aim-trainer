import tkinter as tk
import random
import os
import pygame  # Handles cross-platform audio for Linux/Windows/macOS

class AimGame:
    def __init__(self, root):
        self.root = root
        self.score = 0
        self.health = 10.0
        self.time_left = 60
        self.game_running = False
        
        # Determine the directory of the current script for file safety
        self.base_dir = os.path.dirname(__file__)
        self.score_file = os.path.join(self.base_dir, "scores.txt")
        self.music_file = os.path.join(self.base_dir, "theme.mp3")
        
        # Initialize Pygame Mixer
        pygame.mixer.init()
        
        # UI Setup
        self.label_score = tk.Label(root, text=f"Score: {self.score}", font=("Arial", 18, "bold"))
        self.label_score.pack(pady=5)
        
        self.label_timer = tk.Label(root, text=f"Time: {self.time_left}s", font=("Arial", 12))
        self.label_timer.pack()

        self.health_canvas = tk.Canvas(root, width=200, height=15, bg="#333", highlightthickness=0)
        self.health_canvas.pack(pady=5)
        self.health_bar = self.health_canvas.create_rectangle(0, 0, 200, 15, fill="#2ecc71")
        
        self.canvas = tk.Canvas(root, width=700, height=450, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(pady=10)

        self.draw_menu()

    def draw_menu(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(300, 200, 400, 250, fill="#2ecc71", outline="white", tags="start")
        self.canvas.create_text(350, 225, text="Go!", fill="white", font=("Arial", 14, "bold"), tags="start")
        self.canvas.tag_bind("start", "<Button-1>", lambda e: self.start_game())

    def start_game(self):
        self.game_running = True
        self.canvas.delete("all")
        
        # Audio Logic
        if os.path.exists(self.music_file):
            try:
                pygame.mixer.music.load(self.music_file) 
                pygame.mixer.music.set_volume(0.5)
                pygame.mixer.music.play(-1) # Loop indefinitely
            except pygame.error:
                print("Could not play music. Check if theme.mp3 is valid.")
        
        self.spawn_circle()
        self.tick()

    def tick(self):
        if self.game_running and self.time_left > 0:
            self.time_left -= 1
            self.label_timer.config(text=f"Time: {self.time_left}s")
            self.root.after(1000, self.tick)
        elif self.time_left <= 0 and self.game_running:
            self.end_game("TIME'S UP!")

    def spawn_circle(self):
        if not self.game_running: return
        x, y = random.randint(50, 650), random.randint(50, 400)
        radius = 20
        circle = self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius, 
                                        fill="#3498db", outline="white", width=2)
        
        lifetime = max(600, 1500 - (self.score * 2))
        expire_job = self.root.after(lifetime, lambda: self.miss(circle))
        self.canvas.tag_bind(circle, "<Button-1>", lambda e: self.hit(circle, expire_job))
        
        spawn_speed = max(400, 1000 - (self.score * 2))
        self.root.after(spawn_speed, self.spawn_circle)

    def hit(self, circle, expire_job):
        self.root.after_cancel(expire_job)
        self.canvas.delete(circle)
        self.score += 5
        self.label_score.config(text=f"Score: {self.score}")

    def miss(self, circle):
        if circle in self.canvas.find_all() and self.game_running:
            self.canvas.delete(circle)
            self.health -= 2.5
            self.health_canvas.coords(self.health_bar, 0, 0, self.health * 20, 15)
            if self.health <= 0:
                self.end_game("GAME OVER")

    def save_score(self):
        try:
            with open(self.score_file, "a") as f:
                f.write(f"{self.score}\n")
        except PermissionError:
            print("Error: Linux permission denied while writing scores.txt")

    def get_top_scores(self):
        if not os.path.exists(self.score_file):
            return []
        try:
            with open(self.score_file, "r") as f:
                raw_scores = [line.strip() for line in f if line.strip().isdigit()]
                scores = sorted(list(set(int(s) for s in raw_scores)), reverse=True)
            return scores[:10]
        except:
            return []

    def reset_game(self):
        self.score = 0
        self.health = 10.0
        self.time_left = 60
        self.label_score.config(text=f"Score: {self.score}")
        self.label_timer.config(text=f"Time: {self.time_left}s")
        self.health_canvas.coords(self.health_bar, 0, 0, 200, 15)
        self.draw_menu()

    def end_game(self, text):
        self.game_running = False
        pygame.mixer.music.stop() # Stops audio playback
        
        self.save_score()
        top_10 = self.get_top_scores()
        
        self.canvas.delete("all")
        self.canvas.create_text(350, 40, text=text, fill="white", font=("Arial", 22, "bold"))
        self.canvas.create_text(350, 75, text=f"Your Score: {self.score}", fill="#3498db", font=("Arial", 16))
        
        self.canvas.create_text(350, 120, text="--- TOP 10 BEST SCORES ---", fill="#f1c40f", font=("Arial", 12, "bold"))
        
        for i, s in enumerate(top_10):
            y_pos = 145 + (i * 20)
            color = "#2ecc71" if s == self.score else "white"
            self.canvas.create_text(350, y_pos, text=f"{i+1}. {s} pts", fill=color, font=("Arial", 10))

        # Play Again Button
        self.canvas.create_rectangle(280, 380, 420, 420, fill="#3498db", outline="white", tags="restart")
        self.canvas.create_text(350, 400, text="Play Again", fill="white", font=("Arial", 12, "bold"), tags="restart")
        self.canvas.tag_bind("restart", "<Button-1>", lambda e: self.reset_game())