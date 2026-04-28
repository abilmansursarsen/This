import pygame

WIDTH = 900
HEIGHT = 700
FPS = 60

WHITE = (255, 255, 255)
BLACK = (15, 15, 20)
GRAY = (90, 90, 100)
DARK = (30, 30, 38)
GREEN = (60, 190, 100)
RED = (220, 70, 70)
YELLOW = (240, 210, 70)
BLUE = (60, 120, 230)


def draw_text(surface, text, size, x, y, color=WHITE, center=True):
    font = pygame.font.SysFont("arial", size, bold=True)
    rendered = font.render(str(text), True, color)
    rect = rendered.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(rendered, rect)
    return rect


class Button:
    def __init__(self, x, y, w, h, text, color=BLUE):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color

    def draw(self, surface):
        mouse = pygame.mouse.get_pos()
        current = tuple(min(255, c + 25) for c in self.color) if self.rect.collidepoint(mouse) else self.color
        pygame.draw.rect(surface, current, self.rect, border_radius=12)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=12)
        draw_text(surface, self.text, 28, self.rect.centerx, self.rect.centery)

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


def draw_background(surface):
    surface.fill((22, 115, 55))
    road = pygame.Rect(180, 0, 540, HEIGHT)
    pygame.draw.rect(surface, (55, 55, 60), road)
    pygame.draw.rect(surface, WHITE, (175, 0, 5, HEIGHT))
    pygame.draw.rect(surface, WHITE, (720, 0, 5, HEIGHT))
    for x in [360, 540]:
        for y in range(-40, HEIGHT, 90):
            pygame.draw.rect(surface, (235, 235, 235), (x - 4, y, 8, 45))
