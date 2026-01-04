# settings.py
BLOCK_SIZE = 60 
COLOR_BG = (45, 52, 54)
COLOR_UI = (25, 42, 86)
COLOR_TXT = (245, 246, 250)
COLOR_SCORE = (255, 215, 0)

LEVEL_CONFIG = {
    "EASY":   {"rows": 6,  "cols": 6,  "bombs": 4},
    "MEDIUM": {"rows": 8,  "cols": 8,  "bombs": 10},
    "HARD":   {"rows": 10, "cols": 10, "bombs": 20}
}

WIDTH = 10 * BLOCK_SIZE
HEIGHT = 10 * BLOCK_SIZE + 60