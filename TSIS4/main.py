import json
import os
import sys
import pygame

from game import SnakeGame, SCREEN_W, SCREEN_H, WHITE, BLACK, GRAY, GREEN, RED, BLUE, YELLOW
import db
from sound_manager import SoundManager

SETTINGS_FILE = "settings.json"


def load_settings():
    default = {"snake_color": [0, 200, 80], "grid": True, "sound": True}
    if not os.path.exists(SETTINGS_FILE):
        save_settings(default)
        return default
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            default.update(data)
    except Exception:
        pass
    return default


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


class Button:
    def __init__(self, text, x, y, w, h):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, screen, font):
        mouse = pygame.mouse.get_pos()
        color = (75, 75, 75) if self.rect.collidepoint(mouse) else (50, 50, 50)
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)
        img = font.render(self.text, True, WHITE)
        screen.blit(img, img.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


def draw_text(screen, font, text, x, y, color=WHITE):
    screen.blit(font.render(text, True, color), (x, y))


def username_screen(screen, clock, font, big_font):
    username = ""
    while True:
        screen.fill(BLACK)
        title = big_font.render("Snake Username", True, GREEN)
        screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 120)))
        draw_text(screen, font, "Type your username and press ENTER", 120, 200)
        box = pygame.Rect(120, 250, SCREEN_W - 240, 55)
        pygame.draw.rect(screen, (40, 40, 40), box, border_radius=8)
        pygame.draw.rect(screen, WHITE, box, 2, border_radius=8)
        draw_text(screen, font, username + "_", box.x + 15, box.y + 15, YELLOW)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and username.strip():
                    return username.strip()
                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif len(username) < 16 and event.unicode.isprintable():
                    username += event.unicode
        clock.tick(60)


def main_menu(screen, clock, font, big_font, username):
    buttons = [
        Button("Play", 210, 170, 180, 50),
        Button("Leaderboard", 210, 240, 180, 50),
        Button("Settings", 210, 310, 180, 50),
        Button("Quit", 210, 380, 180, 50),
    ]
    while True:
        screen.fill(BLACK)
        title = big_font.render("TSIS4 Snake", True, GREEN)
        screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 90)))
        draw_text(screen, font, f"Player: {username}", 20, 20)
        for b in buttons:
            b.draw(screen, font)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if buttons[0].clicked(event): return "play"
            if buttons[1].clicked(event): return "leaderboard"
            if buttons[2].clicked(event): return "settings"
            if buttons[3].clicked(event): return "quit"
        clock.tick(60)


def leaderboard_screen(screen, clock, font, big_font):
    back = Button("Back", 220, SCREEN_H - 70, 160, 45)
    error = None
    rows = []
    try:
        rows = db.get_leaderboard()
    except Exception as e:
        error = str(e)
    while True:
        screen.fill(BLACK)
        screen.blit(big_font.render("Leaderboard Top 10", True, YELLOW), (120, 45))
        if error:
            draw_text(screen, font, "Database error:", 40, 130, RED)
            draw_text(screen, font, error[:65], 40, 160, RED)
        else:
            draw_text(screen, font, "Rank  Name           Score   Level   Date", 35, 120, GREEN)
            y = 160
            for i, row in enumerate(rows, 1):
                name, score, level, date = row
                draw_text(screen, font, f"{i:<5} {name:<14} {score:<7} {level:<7} {date}", 35, y)
                y += 34
        back.draw(screen, font)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "quit"
            if back.clicked(event): return "menu"
        clock.tick(60)


def settings_screen(screen, clock, font, big_font, settings, sound_manager=None):
    grid = Button("Toggle Grid", 190, 170, 220, 50)
    sound = Button("Toggle Sound", 190, 240, 220, 50)
    color = Button("Change Color", 190, 310, 220, 50)
    save = Button("Save & Back", 190, 400, 220, 50)
    colors = [[0, 200, 80], [60, 140, 255], [245, 210, 40], [220, 40, 40], [170, 80, 220]]
    idx = 0
    if settings.get("snake_color") in colors:
        idx = colors.index(settings.get("snake_color"))
    while True:
        screen.fill(BLACK)
        screen.blit(big_font.render("Settings", True, BLUE), (210, 70))
        draw_text(screen, font, f"Grid: {'ON' if settings.get('grid') else 'OFF'}", 40, 525)
        draw_text(screen, font, f"Sound: {'ON' if settings.get('sound') else 'OFF'}", 200, 525)
        draw_text(screen, font, f"Color: {settings.get('snake_color')}", 370, 525)
        for b in (grid, sound, color, save): b.draw(screen, font)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "quit"
            if grid.clicked(event): settings["grid"] = not settings.get("grid", True)
            if sound.clicked(event):
                settings["sound"] = not settings.get("sound", False)
                if sound_manager:
                    sound_manager.set_enabled(settings["sound"])
                    sound_manager.play("click")
            if color.clicked(event):
                idx = (idx + 1) % len(colors)
                settings["snake_color"] = colors[idx]
            if save.clicked(event):
                save_settings(settings)
                return "menu"
        clock.tick(60)


def game_over_screen(screen, clock, font, big_font, result):
    retry = Button("Retry", 130, 380, 150, 50)
    menu = Button("Main Menu", 320, 380, 150, 50)
    while True:
        screen.fill(BLACK)
        screen.blit(big_font.render("Game Over", True, RED), (170, 100))
        draw_text(screen, font, f"Score: {result['score']}", 210, 190)
        draw_text(screen, font, f"Level reached: {result['level']}", 210, 230)
        draw_text(screen, font, f"Personal best: {result['best']}", 210, 270)
        retry.draw(screen, font); menu.draw(screen, font)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "quit"
            if retry.clicked(event): return "retry"
            if menu.clicked(event): return "menu"
        clock.tick(60)


def play_game(screen, clock, font, big_font, username, settings, sound_manager=None):
    best = db.get_personal_best(username)
    game = SnakeGame(screen, font, big_font, username, settings, best, sound_manager)
    while not game.game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", None
            game.handle_event(event)
        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(60)
    new_best = max(best, game.score)
    try:
        db.save_score(username, game.score, game.level)
    except Exception as e:
        print("Database save error:", e)
    return "game_over", {"score": game.score, "level": game.level, "best": new_best}


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("TSIS4 Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 22)
    big_font = pygame.font.SysFont("arial", 42, bold=True)
    settings = load_settings()
    sound_manager = SoundManager(settings)
    sound_manager.play_music()
    try:
        db.init_db()
    except Exception as e:
        print("Database init error:", e)
    username = username_screen(screen, clock, font, big_font)
    state = "menu"
    last_result = None
    while True:
        if state == "menu":
            state = main_menu(screen, clock, font, big_font, username)
        elif state == "play":
            state, last_result = play_game(screen, clock, font, big_font, username, settings, sound_manager)
        elif state == "game_over":
            action = game_over_screen(screen, clock, font, big_font, last_result)
            state = "play" if action == "retry" else action
        elif state == "leaderboard":
            state = leaderboard_screen(screen, clock, font, big_font)
        elif state == "settings":
            state = settings_screen(screen, clock, font, big_font, settings, sound_manager)
        elif state == "quit":
            break
    sound_manager.stop_music()
    pygame.quit()


if __name__ == "__main__":
    main()
