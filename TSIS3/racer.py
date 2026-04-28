import random
import time
import pygame

from ui import WIDTH, HEIGHT, WHITE, BLACK, RED, YELLOW, GREEN, BLUE, draw_text, draw_background, Button
from persistence import CAR_COLORS, DIFFICULTY, add_score

LANES = [260, 420, 580]
ROAD_LEFT = 190
ROAD_RIGHT = 710
FINISH_DISTANCE = 3000


class Player:
    def __init__(self, color):
        self.w = 58
        self.h = 92
        self.x = LANES[1] - self.w // 2
        self.y = HEIGHT - 130
        self.color = color
        self.speed = 8
        self.shield = False
        self.crashes = 0

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
        self.x = max(ROAD_LEFT, min(ROAD_RIGHT - self.w, self.x))
        self.y = max(80, min(HEIGHT - self.h - 10, self.y))

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10)
        pygame.draw.rect(screen, (20, 20, 30), (self.x + 10, self.y + 12, self.w - 20, 22), border_radius=5)
        pygame.draw.rect(screen, (20, 20, 30), (self.x + 10, self.y + 58, self.w - 20, 18), border_radius=5)
        pygame.draw.circle(screen, BLACK, (self.x + 8, self.y + 18), 8)
        pygame.draw.circle(screen, BLACK, (self.x + self.w - 8, self.y + 18), 8)
        pygame.draw.circle(screen, BLACK, (self.x + 8, self.y + self.h - 18), 8)
        pygame.draw.circle(screen, BLACK, (self.x + self.w - 8, self.y + self.h - 18), 8)
        if self.shield:
            pygame.draw.circle(screen, (90, 210, 255), self.rect.center, 62, 4)


class FallingObject:
    def __init__(self, kind, lane, y, speed):
        self.kind = kind
        self.lane = lane
        self.y = y
        self.speed = speed
        self.created = time.time()
        self.direction = random.choice([-1, 1])
        self.value = 1
        if kind == "traffic":
            self.w, self.h = 58, 90
            self.color = random.choice([(190, 40, 40), (245, 160, 50), (120, 50, 200), (40, 200, 200)])
        elif kind == "coin":
            self.w, self.h = 34, 34
            self.value = random.choice([1, 2, 5])
            self.color = YELLOW
        elif kind == "oil":
            self.w, self.h = 70, 38
            self.color = (10, 10, 15)
        elif kind == "barrier":
            self.w, self.h = 95, 38
            self.color = RED
        elif kind == "bump":
            self.w, self.h = 120, 26
            self.color = (245, 140, 45)
        elif kind == "nitro_strip":
            self.w, self.h = 110, 34
            self.color = (60, 170, 255)
        else:
            self.w, self.h = 42, 42
            self.color = GREEN
        self.x = lane - self.w // 2

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, speed_bonus=0):
        self.y += self.speed + speed_bonus
        if self.kind == "barrier":
            self.x += self.direction * 1.5
            if self.x < ROAD_LEFT or self.x + self.w > ROAD_RIGHT:
                self.direction *= -1

    def draw(self, screen):
        r = self.rect
        if self.kind == "traffic":
            pygame.draw.rect(screen, self.color, r, border_radius=8)
            pygame.draw.rect(screen, BLACK, (r.x + 10, r.y + 12, r.w - 20, 20), border_radius=5)
            pygame.draw.rect(screen, BLACK, (r.x + 10, r.y + 58, r.w - 20, 18), border_radius=5)
        elif self.kind == "coin":
            pygame.draw.circle(screen, self.color, r.center, self.w // 2)
            pygame.draw.circle(screen, (150, 100, 0), r.center, self.w // 2, 3)
            draw_text(screen, self.value, 18, r.centerx, r.centery, BLACK)
        elif self.kind == "oil":
            pygame.draw.ellipse(screen, self.color, r)
            pygame.draw.ellipse(screen, (65, 65, 75), r, 2)
        elif self.kind == "barrier":
            pygame.draw.rect(screen, self.color, r, border_radius=6)
            for x in range(r.x, r.right, 25):
                pygame.draw.line(screen, WHITE, (x, r.y), (x + 20, r.bottom), 4)
        elif self.kind == "bump":
            pygame.draw.rect(screen, self.color, r, border_radius=5)
            pygame.draw.line(screen, WHITE, (r.x + 5, r.centery), (r.right - 5, r.centery), 3)
        elif self.kind == "nitro_strip":
            pygame.draw.rect(screen, self.color, r, border_radius=8)
            draw_text(screen, "BOOST", 18, r.centerx, r.centery, BLACK)
        elif self.kind == "power":
            colors = {"nitro": BLUE, "shield": (80, 220, 255), "repair": GREEN}
            pygame.draw.rect(screen, colors.get(self.power_type, GREEN), r, border_radius=10)
            label = {"nitro": "N", "shield": "S", "repair": "+"}.get(self.power_type, "P")
            draw_text(screen, label, 28, r.centerx, r.centery, WHITE)


class RacerGame:
    def __init__(self, screen, clock, username, settings):
        self.screen = screen
        self.clock = clock
        self.username = username
        self.settings = settings
        self.diff = DIFFICULTY[settings["difficulty"]]
        self.player = Player(CAR_COLORS[settings["car_color"]])
        self.objects = []
        self.distance = 0
        self.coins = 0
        self.score = 0
        self.running = True
        self.game_over = False
        self.road_scroll = 0
        self.active_power = None
        self.power_end = 0
        self.spawn_timer = 0
        self.base_speed = self.diff["speed"]

    def safe_lane(self):
        player_center = self.player.rect.centerx
        possible = [lane for lane in LANES if abs(lane - player_center) > 80]
        return random.choice(possible or LANES)

    def spawn_objects(self):
        progress = self.distance / 1000
        traffic_chance = self.diff["traffic"] + progress * 0.003
        obstacle_chance = self.diff["obstacles"] + progress * 0.002
        speed = self.base_speed + progress * 0.45

        if random.random() < traffic_chance:
            self.objects.append(FallingObject("traffic", self.safe_lane(), -110, speed))
        if random.random() < obstacle_chance:
            kind = random.choice(["oil", "barrier", "bump"])
            self.objects.append(FallingObject(kind, self.safe_lane(), -70, speed))
        if random.random() < 0.018:
            self.objects.append(FallingObject("coin", random.choice(LANES), -50, speed))
        if random.random() < 0.006:
            obj = FallingObject("power", self.safe_lane(), -55, speed)
            obj.power_type = random.choice(["nitro", "shield", "repair"])
            self.objects.append(obj)
        if random.random() < 0.004:
            self.objects.append(FallingObject("nitro_strip", random.choice(LANES), -50, speed))

    def activate_power(self, power_type):
        if power_type == "repair":
            self.crash_repair()
            self.score += 50
            return
        self.active_power = power_type
        if power_type == "nitro":
            self.power_end = time.time() + 4
        elif power_type == "shield":
            self.player.shield = True
            self.power_end = 0

    def crash_repair(self):
        for obj in self.objects:
            if obj.kind in ["traffic", "oil", "barrier", "bump"] and obj.y > 0:
                self.objects.remove(obj)
                return
        self.player.crashes = max(0, self.player.crashes - 1)

    def end_run(self):
        self.score = int(self.coins * 100 + self.distance + (200 if self.distance >= FINISH_DISTANCE else 0))
        add_score(self.username, self.score, self.distance, self.coins)
        self.game_over = True
        self.running = False

    def handle_collision(self, obj):
        if obj.kind == "coin":
            self.coins += obj.value
            self.score += obj.value * 100
            self.objects.remove(obj)
        elif obj.kind == "power":
            self.activate_power(obj.power_type)
            self.objects.remove(obj)
        elif obj.kind == "nitro_strip":
            self.active_power = "nitro"
            self.power_end = time.time() + 3
            self.objects.remove(obj)
        elif obj.kind in ["traffic", "barrier"]:
            if self.player.shield:
                self.player.shield = False
                self.active_power = None
                self.objects.remove(obj)
            else:
                self.end_run()
        elif obj.kind == "oil":
            self.player.x += random.choice([-55, 55])
            self.objects.remove(obj)
        elif obj.kind == "bump":
            self.distance = max(0, self.distance - 20)
            self.objects.remove(obj)

    def update(self):
        keys = pygame.key.get_pressed()
        self.player.move(keys)

        nitro_bonus = 4 if self.active_power == "nitro" else 0
        self.distance += (self.base_speed + nitro_bonus) * 0.35
        self.score = int(self.coins * 100 + self.distance)
        if self.distance >= FINISH_DISTANCE:
            self.end_run()
            return

        if self.active_power == "nitro" and time.time() > self.power_end:
            self.active_power = None

        self.spawn_objects()
        for obj in self.objects[:]:
            obj.update(nitro_bonus)
            if obj.y > HEIGHT + 120:
                self.objects.remove(obj)
            elif obj.kind == "power" and time.time() - obj.created > 7:
                self.objects.remove(obj)
            elif self.player.rect.colliderect(obj.rect):
                self.handle_collision(obj)

    def draw_hud(self):
        remaining = max(0, FINISH_DISTANCE - self.distance)
        draw_text(self.screen, f"Player: {self.username}", 22, 15, 10, WHITE, center=False)
        draw_text(self.screen, f"Score: {self.score}", 22, 15, 40, WHITE, center=False)
        draw_text(self.screen, f"Coins: {self.coins}", 22, 15, 70, YELLOW, center=False)
        draw_text(self.screen, f"Distance: {int(self.distance)}m", 22, 685, 10, WHITE, center=False)
        draw_text(self.screen, f"Finish in: {int(remaining)}m", 22, 685, 40, WHITE, center=False)
        power = "None"
        if self.active_power == "nitro":
            power = f"Nitro {max(0, int(self.power_end - time.time()))}s"
        elif self.active_power == "shield":
            power = "Shield active"
        draw_text(self.screen, f"Power: {power}", 22, 685, 70, GREEN, center=False)

    def run(self):
        while self.running:
            self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.end_run()

            self.update()
            draw_background(self.screen)
            for obj in self.objects:
                obj.draw(self.screen)
            self.player.draw(self.screen)
            self.draw_hud()
            pygame.display.flip()
        return self.score, int(self.distance), self.coins
