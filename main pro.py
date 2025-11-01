import pygame
import sys
import os
from os import path

# ==================== Global Configuration ====================
pygame.init()
screen = pygame.display.set_mode((560, 560))
pygame.display.set_caption("Sokoban Ice Edition")
clock = pygame.time.Clock()

TILE = 35
ROWS = COLS = 16
MAP_FOLDER = os.path.join(path.dirname(__file__), "maps")


# ==================== Data Class Definitions ====================
class Tile:
    """Single tile with obstacles and special states."""
    def __init__(self, wall=0, box=0, goal=0, ice=0):
        self.wall = wall
        self.box = box
        self.goal = goal
        self.ice = ice


class Player:
    """Player state (grid position + facing)."""
    def __init__(self, x, y, direction="down"):
        self.x = x
        self.y = y
        self.direction = direction


# ==================== Utility Functions ====================
def in_bounds(x, y):
    """Check if coordinates are inside the grid."""
    return 0 <= x < COLS and 0 <= y < ROWS


def load_level(level_index):
    """Load a .map level from the maps folder."""
    filename = os.path.join(MAP_FOLDER, f"level{level_index}.map")
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Level file {filename} not found.")

    grid = []
    player_x, player_y = 0, 0
    with open(filename, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
        for y, line in enumerate(lines):
            row = []
            for x, ch in enumerate(line.split()):
                n = int(ch)
                t = Tile()
                if n == 1:
                    t.wall = 1
                elif n == 2:
                    t.goal = 1
                elif n == 3:
                    t.box = 1
                elif n == 4:
                    player_x, player_y = x, y
                elif n == 6:
                    t.ice = 1
                row.append(t)
            grid.append(row)
    return grid, player_x, player_y


def level_count():
    """Count .map files for total levels."""
    return len([f for f in os.listdir(MAP_FOLDER) if f.endswith(".map")])


# ==================== Main Game Class ====================
class GameApp:
    def __init__(self):
        self.level = 0
        self.grid = []
        self.player = None
        self.load_images()

        # Font fallback
        font_path = self.resolve('img/msyh.ttc')
        if path.exists(font_path):
            self.levelFont = pygame.font.Font(font_path, 20)
        else:
            self.levelFont = pygame.font.SysFont("Arial", 20)

        # Mechanics
        self.allow_pull = True
        self.pull_mode = False
        self.pull_limit = 2

        self.load_level(self.level)
        self.run_game()

    def resolve(self, filename):
        return path.join(path.dirname(__file__), filename)

    def load_images(self):
        base = self.resolve('img')
        self.background = pygame.image.load(path.join(base, 'bg.jpg'))
        self.wall = pygame.image.load(path.join(base, 'wall.png'))
        self.ball = pygame.image.load(path.join(base, 'ball.png'))
        self.box = pygame.image.load(path.join(base, 'box.png'))
        self.down_people = pygame.image.load(path.join(base, 'down.png'))
        self.left_people = pygame.image.load(path.join(base, 'left.png'))
        self.right_people = pygame.image.load(path.join(base, 'right.png'))
        self.up_people = pygame.image.load(path.join(base, 'up.png'))
        self.ice_tile = pygame.Surface((TILE, TILE))
        self.ice_tile.fill((100, 180, 255))

    def load_level(self, level):
        self.grid, px, py = load_level(level)
        self.player = Player(px, py)
        self.update_rules_for_level()
        print(f"Loaded Level {self.level + 1} (Pulls: {self.pull_limit})")

    def update_rules_for_level(self):
        """Reset per-level rules."""
        self.allow_pull = True
        self.pull_limit = 2
        self.pull_mode = False

    def render(self):
        screen.blit(self.background, (0, 0))
        for y in range(ROWS):
            for x in range(COLS):
                tile = self.grid[y][x]
                if tile.ice:
                    screen.blit(self.ice_tile, (x * TILE, y * TILE))
                if tile.goal:
                    screen.blit(self.ball, (x * TILE + 2, y * TILE + 2))
                if tile.wall:
                    screen.blit(self.wall, (x * TILE, y * TILE - 13))
                if tile.box:
                    screen.blit(self.box, (x * TILE, y * TILE - 11))

        direction_img = {
            'down': self.down_people,
            'left': self.left_people,
            'right': self.right_people,
            'up': self.up_people
        }[self.player.direction]
        screen.blit(direction_img, (self.player.x * TILE - 7, self.player.y * TILE - 27))

        # HUD
        levelText = self.levelFont.render(f'Level {self.level + 1}', True, (0, 0, 0))
        screen.blit(levelText, (470, 5))
        modeText = f"Pull Mode ({self.pull_limit})" if self.pull_mode else f"Push Mode | Pulls: {self.pull_limit}"
        mode_render = self.levelFont.render(modeText, True, (0, 0, 0))
        screen.blit(mode_render, (360, 30))

    def move(self, dx, dy, direction):
        self.player.direction = direction

        # --- KEY FIX #1: auto-exit pull mode if no pulls left, so player never gets stuck
        if self.pull_mode and (not self.allow_pull or self.pull_limit <= 0):
            self.pull_mode = False

        x, y = self.player.x, self.player.y
        nx, ny = x + dx, y + dy
        if not in_bounds(nx, ny):
            return
        tile = self.grid[ny][nx]

        if not self.pull_mode:
            # Push logic
            if not tile.wall and not tile.box:
                self.player.x, self.player.y = nx, ny
                self.slide_on_ice(dx, dy)
            elif tile.box:
                bx, by = nx + dx, ny + dy
                if in_bounds(bx, by) and not self.grid[by][bx].wall and not self.grid[by][bx].box:
                    self.grid[ny][nx].box = 0
                    self.grid[by][bx].box = 1

                    # Slide the box on ice
                    fbx, fby = self.slide_box_on_ice(bx, by, dx, dy)
                    if (fbx, fby) != (bx, by):
                        self.grid[by][bx].box = 0
                        self.grid[fby][fbx].box = 1

                    self.player.x, self.player.y = nx, ny
                    self.slide_on_ice(dx, dy)
                    self.check_win()
        else:
            # Pull logic (only when pulls remain)
            if self.allow_pull and self.pull_limit > 0:
                bx, by = x - dx, y - dy
                if in_bounds(bx, by) and self.grid[by][bx].box:
                    if not tile.wall and not tile.box:
                        self.grid[by][bx].box = 0
                        self.grid[y][x].box = 1

                        self.player.x, self.player.y = nx, ny
                        self.slide_on_ice(dx, dy)

                        if self.grid[y][x].ice:
                            fbx, fby = self.slide_box_on_ice(x, y, dx, dy)
                            self.grid[y][x].box = 0
                            self.grid[fby][fbx].box = 1

                        self.pull_limit -= 1
                        # --- KEY FIX #2: if pulls reach zero, switch back to push automatically
                        if self.pull_limit <= 0:
                            self.pull_mode = False

                        self.check_win()

    def slide_on_ice(self, dx, dy):
        """Slide player across continuous ice; step off one tile if starting on ice."""
        initial_on_ice = self.grid[self.player.y][self.player.x].ice
        while True:
            nx, ny = self.player.x + dx, self.player.y + dy
            if not in_bounds(nx, ny):
                break
            tile = self.grid[ny][nx]
            if tile.wall or tile.box:
                break
            if tile.ice:
                self.player.x, self.player.y = nx, ny
            else:
                break
        if initial_on_ice:
            nx, ny = self.player.x + dx, self.player.y + dy
            if in_bounds(nx, ny):
                nt = self.grid[ny][nx]
                if not nt.wall and not nt.box:
                    self.player.x, self.player.y = nx, ny

    def slide_box_on_ice(self, bx, by, dx, dy):
        """Slide a box across continuous ice; step off one tile if starting on ice."""
        x, y = bx, by
        initial_on_ice = self.grid[y][x].ice
        while True:
            nx, ny = x + dx, y + dy
            if not in_bounds(nx, ny):
                break
            ntile = self.grid[ny][nx]
            if ntile.wall or ntile.box:
                break
            if ntile.ice:
                x, y = nx, ny
            else:
                break
        if initial_on_ice:
            nx, ny = x + dx, y + dy
            if in_bounds(nx, ny):
                ntile = self.grid[ny][nx]
                if not ntile.wall and not ntile.box:
                    x, y = nx, ny
        return x, y

    def check_win(self):
        """Level complete if all goals are covered by boxes."""
        for y in range(ROWS):
            for x in range(COLS):
                if self.grid[y][x].goal and not self.grid[y][x].box:
                    return
        self.level += 1
        if self.level >= level_count():
            print("All levels cleared! Restarting from Level 1.")
            self.level = 0
        self.load_level(self.level)

    def run_game(self):
        while True:
            clock.tick(60)
            self.render()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_LEFT, pygame.K_a):
                        self.move(-1, 0, "left")
                    elif e.key in (pygame.K_RIGHT, pygame.K_d):
                        self.move(1, 0, "right")
                    elif e.key in (pygame.K_UP, pygame.K_w):
                        self.move(0, -1, "up")
                    elif e.key in (pygame.K_DOWN, pygame.K_s):
                        self.move(0, 1, "down")
                    elif e.key == pygame.K_SPACE:
                        # --- KEY FIX #3: toggle rules
                        # Always allow Pull -> Push; allow Push -> Pull only if pulls remain
                        if self.pull_mode:
                            self.pull_mode = False
                        else:
                            if self.allow_pull and self.pull_limit > 0:
                                self.pull_mode = True
                    elif e.key == pygame.K_r:
                        self.load_level(self.level)
            pygame.display.update()


if __name__ == '__main__':
    GameApp()
