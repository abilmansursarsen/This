import pygame

from ui import WIDTH, HEIGHT, FPS, WHITE, BLACK, DARK, BLUE, RED, GREEN, YELLOW, draw_text, Button
from racer import RacerGame
from persistence import load_settings, save_settings, load_leaderboard, CAR_COLORS, DIFFICULTY

pygame.init()
pygame.display.set_caption("TSIS3 Racer Game")
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()


def username_screen():
    name = ""
    while True:
        clock.tick(FPS)
        screen.fill(DARK)
        draw_text(screen, "Enter your name", 46, WIDTH // 2, 180)
        pygame.draw.rect(screen, BLACK, (260, 280, 380, 60), border_radius=10)
        pygame.draw.rect(screen, WHITE, (260, 280, 380, 60), 2, border_radius=10)
        draw_text(screen, name or "Type here...", 30, WIDTH // 2, 310, WHITE if name else (130, 130, 140))
        draw_text(screen, "Press Enter to continue", 22, WIDTH // 2, 380, YELLOW)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name.strip():
                    return name.strip()[:14]
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif len(name) < 14 and event.unicode.isprintable():
                    name += event.unicode
        pygame.display.flip()


def main_menu():
    buttons = [
        Button(330, 230, 240, 58, "Play", GREEN),
        Button(330, 310, 240, 58, "Leaderboard", BLUE),
        Button(330, 390, 240, 58, "Settings", YELLOW),
        Button(330, 470, 240, 58, "Quit", RED),
    ]
    while True:
        clock.tick(FPS)
        screen.fill(DARK)
        draw_text(screen, "TSIS3 RACER", 58, WIDTH // 2, 120)
        draw_text(screen, "Advanced Driving, Leaderboard & Power-Ups", 24, WIDTH // 2, 170, YELLOW)
        for b in buttons:
            b.draw(screen)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            for index, button in enumerate(buttons):
                if button.clicked(event):
                    return ["play", "leaderboard", "settings", "quit"][index]
        pygame.display.flip()


def leaderboard_screen():
    back = Button(330, 610, 240, 55, "Back", BLUE)
    while True:
        clock.tick(FPS)
        screen.fill(DARK)
        draw_text(screen, "Top 10 Leaderboard", 48, WIDTH // 2, 70)
        board = load_leaderboard()
        y = 140
        draw_text(screen, "Rank   Name          Score     Distance", 24, WIDTH // 2, 110, YELLOW)
        if not board:
            draw_text(screen, "No scores yet", 32, WIDTH // 2, 300)
        for i, item in enumerate(board[:10], start=1):
            line = f"{i:>2}.   {item['name']:<12} {item['score']:<8} {item['distance']}m"
            draw_text(screen, line, 25, WIDTH // 2, y, WHITE)
            y += 42
        back.draw(screen)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if back.clicked(event):
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
        pygame.display.flip()


def settings_screen(settings):
    color_names = list(CAR_COLORS.keys())
    difficulty_names = list(DIFFICULTY.keys())
    buttons = [
        Button(290, 210, 320, 55, "Toggle Sound", BLUE),
        Button(290, 290, 320, 55, "Change Car Color", GREEN),
        Button(290, 370, 320, 55, "Change Difficulty", YELLOW),
        Button(290, 540, 320, 55, "Back", RED),
    ]
    while True:
        clock.tick(FPS)
        screen.fill(DARK)
        draw_text(screen, "Settings", 52, WIDTH // 2, 80)
        draw_text(screen, f"Sound: {'ON' if settings['sound'] else 'OFF'}", 28, WIDTH // 2, 155)
        draw_text(screen, f"Car color: {settings['car_color']}", 28, WIDTH // 2, 455, CAR_COLORS[settings['car_color']])
        draw_text(screen, f"Difficulty: {settings['difficulty']}", 28, WIDTH // 2, 495)
        for b in buttons:
            b.draw(screen)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if buttons[0].clicked(event):
                settings["sound"] = not settings["sound"]
                save_settings(settings)
            if buttons[1].clicked(event):
                index = color_names.index(settings["car_color"])
                settings["car_color"] = color_names[(index + 1) % len(color_names)]
                save_settings(settings)
            if buttons[2].clicked(event):
                index = difficulty_names.index(settings["difficulty"])
                settings["difficulty"] = difficulty_names[(index + 1) % len(difficulty_names)]
                save_settings(settings)
            if buttons[3].clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                return settings
        pygame.display.flip()


def game_over_screen(score, distance, coins):
    retry = Button(300, 390, 300, 58, "Retry", GREEN)
    menu = Button(300, 470, 300, 58, "Main Menu", BLUE)
    while True:
        clock.tick(FPS)
        screen.fill(DARK)
        draw_text(screen, "Game Over", 58, WIDTH // 2, 130, RED)
        draw_text(screen, f"Score: {score}", 32, WIDTH // 2, 220)
        draw_text(screen, f"Distance: {distance}m", 32, WIDTH // 2, 265)
        draw_text(screen, f"Coins: {coins}", 32, WIDTH // 2, 310, YELLOW)
        retry.draw(screen)
        menu.draw(screen)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if retry.clicked(event):
                return "retry"
            if menu.clicked(event):
                return "menu"
        pygame.display.flip()


def main():
    settings = load_settings()
    while True:
        action = main_menu()
        if action == "quit":
            break
        if action == "leaderboard":
            leaderboard_screen()
        elif action == "settings":
            settings = settings_screen(settings)
        elif action == "play":
            username = username_screen()
            while True:
                settings = load_settings()
                game = RacerGame(screen, clock, username, settings)
                score, distance, coins = game.run()
                decision = game_over_screen(score, distance, coins)
                if decision == "menu":
                    break
    pygame.quit()


if __name__ == "__main__":
    main()
