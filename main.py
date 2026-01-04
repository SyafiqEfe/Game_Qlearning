# main.py
import pygame
import random
from environment import GameEnv
from settings import *

def main():
    env = GameEnv()
    current_mode = "MENU"
    active_lvl = "EASY"
    running = True

    while running:
        if current_mode == "MENU":
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
            choice = env.draw_menu()
            if choice:
                active_lvl = choice
                env.create_grid(active_lvl)
                env.reset()
                current_mode = "PLAY"
            pygame.time.delay(150)

        elif current_mode == "PLAY":
            env.draw()
            if env.draw_button("BACK", WIDTH-75, HEIGHT-42, 60, 25, (149, 165, 166), (127, 140, 141)):
                current_mode = "MENU"
            pygame.display.flip()

            action = -1
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:    action = 0
                    if event.key == pygame.K_DOWN:  action = 1
                    if event.key == pygame.K_LEFT:  action = 2
                    if event.key == pygame.K_RIGHT: action = 3

            if action != -1:
                reward, done = env.step(action)
                if done:
                    # Gambar satu frame terakhir agar robot terlihat di posisi harta/bom
                    env.draw()
                    pygame.display.flip()

                    if reward < 0: # Kalah (Bom)
                        for _ in range(15):
                            ox, oy = random.randint(-10, 10), random.randint(-10, 10)
                            env.draw(offset=(ox, oy))
                            pygame.display.flip()
                            pygame.time.delay(20)
                        env.draw_overlay("BOOM! TRY AGAIN", (231, 76, 60))
                    else: # Menang (Harta)
                        new_record = env.save_high_score(active_lvl, env.moves)
                        msg = "NEW RECORD!" if new_record else "VICTORY!"
                        env.draw_overlay(msg, (46, 204, 113))
                    
                    pygame.time.delay(1200)
                    env.create_grid(active_lvl)
                    env.reset()

            env.clock.tick(30)
    pygame.quit()

if __name__ == "__main__":
    main()