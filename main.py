import pygame
import random
import asyncio

# Initialize pygame
pygame.init()

# Screen setup
WIDTH, HEIGHT = 400, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")

# Colors
BLUE = (135, 206, 250)
GREEN = (0, 200, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Clock
clock = pygame.time.Clock()
FPS = 60

# Bird
bird_radius = 20
bird_x = 80
bird_y = HEIGHT // 2
bird_velocity = 0
gravity = 0.2
jump_strength = -5

# Pipes
pipe_width = 60
pipe_gap = 160
pipe_speed = 2  # 🐢 Slower pipes = more reaction time
pipe_list = []

# Score
score = 0
font = pygame.font.Font(None, 36)

def create_pipe():
    top_height = random.randint(50, HEIGHT - pipe_gap - 50)
    bottom_height = HEIGHT - top_height - pipe_gap
    return {
        "top": pygame.Rect(WIDTH, 0, pipe_width, top_height),
        "bottom": pygame.Rect(WIDTH, top_height + pipe_gap, pipe_width, bottom_height),
        "passed": False
    }

# Game loop
running = True
spawn_pipe = pygame.USEREVENT
pygame.time.set_timer(spawn_pipe, 3000)  # 🕳️ Pipes spaced 3 seconds apart


async def main():

    global running, bird_velocity, bird_y, score, pipe_list

    while running:
        SCREEN.fill(BLUE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                bird_velocity = jump_strength

            if event.type == spawn_pipe:
                pipe_list.append(create_pipe())

        # Apply gravity
        bird_velocity += gravity
        bird_y += bird_velocity

        # Stay in bounds
        if bird_y + bird_radius * 2 > HEIGHT:
            bird_y = HEIGHT - bird_radius * 2
            bird_velocity = 0
        if bird_y < 0:
            bird_y = 0
            bird_velocity = 0

        # Bird
        bird_rect = pygame.Rect(bird_x, bird_y, bird_radius * 2, bird_radius * 2)
        pygame.draw.ellipse(SCREEN, YELLOW, bird_rect)

        # Pipes
        for pipe in pipe_list:
            pipe["top"].x -= pipe_speed
            pipe["bottom"].x -= pipe_speed

            pygame.draw.rect(SCREEN, GREEN, pipe["top"])
            pygame.draw.rect(SCREEN, GREEN, pipe["bottom"])

            # Scoring
            if not pipe["passed"] and pipe["top"].x + pipe_width < bird_x:
                pipe["passed"] = True
                score += 1

        # Clean up pipes
        pipe_list = [pipe for pipe in pipe_list if pipe["top"].x + pipe_width > 0]

        # Collision
        for pipe in pipe_list:
            if bird_rect.colliderect(pipe["top"]) or bird_rect.colliderect(pipe["bottom"]):
                running = False

        # Score text
        score_text = font.render(f"Score: {score}", True, BLACK)
        SCREEN.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 10))

        # Close button
        close_text = font.render('X', True, WHITE)
        close_rect = pygame.Rect(WIDTH - 35, 5, 30, 30)
        pygame.draw.rect(SCREEN, RED, close_rect)
        SCREEN.blit(close_text, (WIDTH - 27, 7))

        # Close click
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()
        if close_rect.collidepoint(mouse_pos) and mouse_click[0]:
            running = False

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())