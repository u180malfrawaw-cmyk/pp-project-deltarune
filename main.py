import pygame
pygame.init()
WINDOW_WIDTH = 1152
WINDOW_HEIGHT = 768
window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
RENDER_WIDTH = 576
RENDER_HEIGHT = 384
render_surface = pygame.Surface((RENDER_WIDTH, RENDER_HEIGHT))
clock = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

# TU IDZIE KOD

    scaled_surface = pygame.transform.scale(
        render_surface,
        (WINDOW_WIDTH, WINDOW_HEIGHT)
    )
    window.blit(scaled_surface, (0, 0))
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
