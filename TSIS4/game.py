import random
import pygame

CELL = 20
COLS = 30
ROWS = 24
WIDTH = COLS * CELL
HEIGHT = ROWS * CELL
TOP = 60
SCREEN_W = WIDTH
SCREEN_H = HEIGHT + TOP

BLACK = (20, 20, 20)
WHITE = (240, 240, 240)
GRAY = (70, 70, 70)
DARK_GRAY = (35, 35, 35)
RED = (220, 40, 40)
DARK_RED = (110, 0, 0)
GREEN = (0, 200, 80)
BLUE = (60, 140, 255)
YELLOW = (245, 210, 40)
PURPLE = (170, 80, 220)
CYAN = (70, 220, 220)
ORANGE = (245, 140, 20)

NORMAL_FOODS = [
    {"points": 1, "color": GREEN, "life": 9000},
    {"points": 3, "color": YELLOW, "life": 6500},
    {"points": 5, "color": ORANGE, "life": 4500},
]
POWER_TYPES = {
    "speed": {"color": BLUE, "duration": 5000},
    "slow": {"color": CYAN, "duration": 5000},
    "shield": {"color": PURPLE, "duration": None},
}


class SnakeGame:
    def __init__(self, screen, font, big_font, username, settings, personal_best=0, sound=None):
        self.screen = screen
        self.font = font
        self.big_font = big_font
        self.username = username
        self.settings = settings
        self.personal_best = personal_best
        self.sound = sound
        self.reset()

    def reset(self):
        self.snake = [(8, 10), (7, 10), (6, 10)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.level = 1
        self.eaten = 0
        self.base_delay = 135
        self.last_move = pygame.time.get_ticks()
        self.game_over = False
        self.obstacles = set()
        self.food = None
        self.poison = None
        self.power = None
        self.active_power = None
        self.active_until = 0
        self.shield = False
        self.spawn_food()
        self.spawn_poison()
        self.spawn_power()

    def random_empty_cell(self):
        blocked = set(self.snake) | self.obstacles
        if self.food:
            blocked.add(self.food["pos"])
        if self.poison:
            blocked.add(self.poison["pos"])
        if self.power:
            blocked.add(self.power["pos"])
        for _ in range(1000):
            p = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
            if p not in blocked:
                return p
        return None

    def spawn_food(self):
        pos = self.random_empty_cell()
        if pos:
            f = random.choice(NORMAL_FOODS).copy()
            f["pos"] = pos
            f["born"] = pygame.time.get_ticks()
            self.food = f

    def spawn_poison(self):
        if random.random() < 0.45:
            pos = self.random_empty_cell()
            if pos:
                self.poison = {"pos": pos, "born": pygame.time.get_ticks(), "life": 8500}

    def spawn_power(self):
        if self.power is None and random.random() < 0.35:
            pos = self.random_empty_cell()
            if pos:
                kind = random.choice(list(POWER_TYPES.keys()))
                self.power = {"pos": pos, "kind": kind, "born": pygame.time.get_ticks(), "life": 8000}

    def create_obstacles(self):
        self.obstacles.clear()
        if self.level < 3:
            return
        head = self.snake[0]
        safe_area = {
            head,
            (head[0] + 1, head[1]),
            (head[0] - 1, head[1]),
            (head[0], head[1] + 1),
            (head[0], head[1] - 1),
            (head[0] + 2, head[1]),
            (head[0] - 2, head[1]),
            (head[0], head[1] + 2),
            (head[0], head[1] - 2),
        }
        count = 4 + self.level * 2
        while len(self.obstacles) < count:
            p = (random.randint(1, COLS - 2), random.randint(1, ROWS - 2))
            if p not in self.snake and p not in safe_area:
                self.obstacles.add(p)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w) and self.direction != (0, 1):
                self.next_direction = (0, -1)
            elif event.key in (pygame.K_DOWN, pygame.K_s) and self.direction != (0, -1):
                self.next_direction = (0, 1)
            elif event.key in (pygame.K_LEFT, pygame.K_a) and self.direction != (1, 0):
                self.next_direction = (-1, 0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d) and self.direction != (-1, 0):
                self.next_direction = (1, 0)

    def current_delay(self):
        delay = max(55, self.base_delay - (self.level - 1) * 10)
        now = pygame.time.get_ticks()
        if self.active_power == "speed" and now < self.active_until:
            delay = max(40, delay - 45)
        elif self.active_power == "slow" and now < self.active_until:
            delay += 65
        return delay

    def update_timers(self):
        now = pygame.time.get_ticks()
        if self.food and now - self.food["born"] > self.food["life"]:
            self.spawn_food()
        if self.poison and now - self.poison["born"] > self.poison["life"]:
            self.poison = None
            self.spawn_poison()
        if self.power and now - self.power["born"] > self.power["life"]:
            self.power = None
        if self.active_power in ("speed", "slow") and now >= self.active_until:
            self.active_power = None
        if self.power is None and random.random() < 0.006:
            self.spawn_power()
        if self.poison is None and random.random() < 0.004:
            self.spawn_poison()

    def update(self):
        self.update_timers()
        now = pygame.time.get_ticks()
        if now - self.last_move < self.current_delay():
            return
        self.last_move = now
        self.direction = self.next_direction
        head = self.snake[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])

        hit_wall = new_head[0] < 0 or new_head[0] >= COLS or new_head[1] < 0 or new_head[1] >= ROWS
        hit_self = new_head in self.snake[:-1]
        hit_obstacle = new_head in self.obstacles

        if hit_wall or hit_self or hit_obstacle:
            if self.shield:
                if self.sound:
                    self.sound.play("shield")
                self.shield = False
                self.active_power = None
                self.active_until = 0
                return
            if self.sound:
                self.sound.play("crash")
            self.game_over = True
            return

        self.snake.insert(0, new_head)
        grow = False

        if self.food and new_head == self.food["pos"]:
            if self.sound:
                self.sound.play("eat")
            self.score += self.food["points"] * 10
            self.eaten += 1
            grow = True
            self.spawn_food()
            if self.eaten % 4 == 0:
                self.level += 1
                self.create_obstacles()

        if self.poison and new_head == self.poison["pos"]:
            if self.sound:
                self.sound.play("poison")
            self.poison = None
            for _ in range(2):
                if len(self.snake) > 1:
                    self.snake.pop()
            if len(self.snake) <= 1:
                if self.sound:
                    self.sound.play("crash")
                self.game_over = True
                return

        if self.power and new_head == self.power["pos"]:
            if self.sound:
                self.sound.play("powerup")
            kind = self.power["kind"]
            self.power = None
            self.active_power = kind
            if kind == "shield":
                self.shield = True
                self.active_until = 0
            else:
                self.active_until = pygame.time.get_ticks() + POWER_TYPES[kind]["duration"]
                self.shield = False

        if not grow:
            self.snake.pop()

    def draw_cell(self, pos, color, inset=1):
        x, y = pos
        rect = pygame.Rect(x * CELL + inset, TOP + y * CELL + inset, CELL - inset * 2, CELL - inset * 2)
        pygame.draw.rect(self.screen, color, rect, border_radius=4)

    def draw_grid(self):
        if not self.settings.get("grid", True):
            return
        for x in range(0, WIDTH, CELL):
            pygame.draw.line(self.screen, DARK_GRAY, (x, TOP), (x, SCREEN_H))
        for y in range(TOP, SCREEN_H, CELL):
            pygame.draw.line(self.screen, DARK_GRAY, (0, y), (WIDTH, y))

    def draw(self):
        self.screen.fill(BLACK)
        pygame.draw.rect(self.screen, (28, 28, 28), (0, TOP, WIDTH, HEIGHT))
        self.draw_grid()

        for p in self.obstacles:
            self.draw_cell(p, GRAY, 2)
        if self.food:
            self.draw_cell(self.food["pos"], self.food["color"], 3)
        if self.poison:
            self.draw_cell(self.poison["pos"], DARK_RED, 3)
        if self.power:
            self.draw_cell(self.power["pos"], POWER_TYPES[self.power["kind"]]["color"], 3)

        snake_color = tuple(self.settings.get("snake_color", [0, 200, 80]))
        for i, p in enumerate(self.snake):
            self.draw_cell(p, WHITE if i == 0 else snake_color, 2)

        power_text = "None"
        if self.active_power == "shield" and self.shield:
            power_text = "Shield"
        elif self.active_power in ("speed", "slow"):
            remain = max(0, (self.active_until - pygame.time.get_ticks()) // 1000)
            power_text = f"{self.active_power} {remain}s"

        info = f"User: {self.username} | Score: {self.score} | Level: {self.level} | Best: {self.personal_best} | Power: {power_text}"
        img = self.font.render(info, True, WHITE)
        self.screen.blit(img, (10, 18))
