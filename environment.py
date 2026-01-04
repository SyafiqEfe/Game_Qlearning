# environment.py
import pygame
import random
import os
from settings import *

class GameEnv:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Treasure Hunter Pro")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 18, bold=True)
        self.menu_font = pygame.font.SysFont("Arial", 24, bold=True)
        
        self.rows = 6
        self.cols = 6
        self.current_level = "EASY"
        self.moves = 0
        self.high_scores = self.load_high_scores()
        
        try:
            self.img_agent = pygame.transform.scale(pygame.image.load("assets/robot.png"), (BLOCK_SIZE-10, BLOCK_SIZE-10))
            self.img_goal = pygame.transform.scale(pygame.image.load("assets/treasure.png"), (BLOCK_SIZE-10, BLOCK_SIZE-10))
            self.img_trap = pygame.transform.scale(pygame.image.load("assets/bomb.png"), (BLOCK_SIZE-10, BLOCK_SIZE-10))
        except:
            self.img_agent = self.img_goal = self.img_trap = None

        self.grid = []
        self.agent_pos = [0, 0]

    def load_high_scores(self):
        scores = {"EASY": 999, "MEDIUM": 999, "HARD": 999}
        if os.path.exists("highscore.txt"):
            with open("highscore.txt", "r") as f:
                for line in f:
                    parts = line.strip().split(":")
                    if len(parts) == 2: scores[parts[0]] = int(parts[1])
        return scores

    def save_high_score(self, level, score):
        if score < self.high_scores[level]:
            self.high_scores[level] = score
            with open("highscore.txt", "w") as f:
                for lvl, val in self.high_scores.items():
                    f.write(f"{lvl}:{val}\n")
            return True
        return False

    def create_grid(self, level):
        conf = LEVEL_CONFIG[level]
        self.rows = conf["rows"]
        self.cols = conf["cols"]
        self.current_level = level
        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        forbidden = [(0, 0), (self.rows-1, self.cols-1)]
        
        placed = 0
        while placed < conf["bombs"]:
            r, c = random.randint(0, self.rows-1), random.randint(0, self.cols-1)
            if self.grid[r][c] == 0 and (r, c) not in forbidden:
                self.grid[r][c] = 2
                placed += 1
        self.grid[self.rows-1][self.cols-1] = 1

    def reset(self):
        self.agent_pos = [0, 0]
        self.moves = 0

    def step(self, action):
        r, c = self.agent_pos
        new_r, new_c = r, c
        
        # Hitung posisi baru
        if action == 0 and r > 0: new_r -= 1
        elif action == 1 and r < self.rows-1: new_r += 1
        elif action == 2 and c > 0: new_c -= 1
        elif action == 3 and c < self.cols-1: new_c += 1
        
        # Jika posisi berubah (robot bergerak)
        if [new_r, new_c] != self.agent_pos:
            self.agent_pos = [new_r, new_c] # Pindahkan karakter DULU
            self.moves += 1
            
            target = self.grid[new_r][new_c]
            if target == 1: return 100, True  # Menang (setelah pindah)
            if target == 2: return -100, True # Kalah (setelah pindah)
            
        return -1, False

    def draw_button(self, text, x, y, w, h, color, hover_color):
        mouse = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()
        rect = pygame.Rect(x, y, w, h)
        curr_color = hover_color if rect.collidepoint(mouse) else color
        pygame.draw.rect(self.screen, curr_color, rect, border_radius=8)
        txt = self.font.render(text, True, (255, 255, 255))
        self.screen.blit(txt, (x + (w - txt.get_width())//2, y + (h - txt.get_height())//2))
        return rect.collidepoint(mouse) and click[0] == 1

    def draw_menu(self):
        self.screen.fill(COLOR_BG)
        title = self.menu_font.render("TREASURE HUNTER", True, COLOR_TXT)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        e = self.draw_button("EASY", WIDTH//2 - 90, 180, 180, 45, (46, 204, 113), (39, 174, 96))
        m = self.draw_button("MEDIUM", WIDTH//2 - 90, 240, 180, 45, (241, 196, 15), (211, 175, 14))
        h = self.draw_button("HARD", WIDTH//2 - 90, 300, 180, 45, (231, 76, 60), (192, 57, 43))
        pygame.display.flip()
        if e: return "EASY"
        if m: return "MEDIUM"
        if h: return "HARD"
        return None

    def draw(self, offset=(0, 0)):
        self.screen.fill(COLOR_BG)
        ox, oy = offset
        margin_x = (WIDTH - (self.cols * BLOCK_SIZE)) // 2
        margin_y = ((HEIGHT - 60) - (self.rows * BLOCK_SIZE)) // 2

        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(margin_x + c*BLOCK_SIZE + ox, margin_y + r*BLOCK_SIZE + oy, BLOCK_SIZE, BLOCK_SIZE)
                pygame.draw.rect(self.screen, (60, 63, 65), rect, 1)
                pos = (margin_x + c*BLOCK_SIZE + 5 + ox, margin_y + r*BLOCK_SIZE + 5 + oy)
                if self.grid[r][c] == 1: 
                    if self.img_goal: self.screen.blit(self.img_goal, pos)
                elif self.grid[r][c] == 2:
                    if self.img_trap: self.screen.blit(self.img_trap, pos)

        # Gambar Agent DI ATAS objek harta/bom
        a_pos = (margin_x + self.agent_pos[1]*BLOCK_SIZE + 5 + ox, margin_y + self.agent_pos[0]*BLOCK_SIZE + 5 + oy)
        if self.img_agent: self.screen.blit(self.img_agent, a_pos)

        pygame.draw.rect(self.screen, COLOR_UI, (0, HEIGHT-60, WIDTH, 60))
        best = self.high_scores[self.current_level]
        best_txt = "None" if best == 999 else best
        info = self.font.render(f"MOVES: {self.moves} | BEST: {best_txt}", True, COLOR_SCORE)
        self.screen.blit(info, (20, HEIGHT - 38))

    def draw_overlay(self, text, color):
        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        self.screen.blit(s, (0, 0))
        big_f = pygame.font.SysFont("Arial", 40, bold=True)
        txt = big_f.render(text, True, color)
        self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 30))
        pygame.display.flip()