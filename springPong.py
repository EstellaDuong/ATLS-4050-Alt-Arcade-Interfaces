# /dev/cu.usbmodem1101
import pygame
import random
import serial
import time

# ----------------- SETUP -----------------
WIDTH, HEIGHT = 800, 600
FPS = 60

PADDLE_WIDTH, PADDLE_HEIGHT = 20, 100
BALL_SIZE = 20

# Spring sensor values
REST_DIST = 23.0
MIN_DIST = 2.0
MAX_MOMENTUM = 60
MIN_MOMENTUM = 1

friction = 0.96
wall_slowing = 0.75

colors = [
    (0, 255, 0),     # Green
    (255, 255, 0),   # Yellow
    (255, 165, 0),   # Orange
    (255, 0, 0)      # Red
]

ser = serial.Serial('/dev/cu.usbmodem1101', 9600, timeout=1)
time.sleep(2)

# ----------------- GAME SETUP -----------------
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spring Pong")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Courier", 28)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# AI paddle (LEFT side)
ai_x = 50
ai_y = HEIGHT // 2 - PADDLE_HEIGHT // 2
ai_speed = 4

# Player paddle (RIGHT side)
player_x = WIDTH - 70
player_y = HEIGHT // 2 - PADDLE_HEIGHT // 2
momentum = 0
launching = False

# Ball
ball_x = WIDTH // 2
ball_y = HEIGHT // 2
ball_dx = random.choice([-8, 8])   # horizontal speed
ball_dy = random.choice([-3, 3])   # vertical speed

# Scores
player_score = 0
ai_score = 0

# ----------------- FUNCTIONS -----------------
def read_sensor():
    line = ser.readline().decode().strip()
    if line:
        try:
            dist_str, hold_str = line.split(",")
            distance = float(dist_str)
            holding = bool(int(hold_str))
            return distance, holding
        except:
            return None, None
    return None, None

def reset_ball():
    global ball_x, ball_y, ball_dx, ball_dy
    ball_x = WIDTH // 2
    ball_y = HEIGHT // 2
    ball_dx = random.choice([-10, 10])
    ball_dy = random.choice([-3, 3])

def change_color(color_array, t):
    n = len(color_array) - 1
    scaled = t * n 
    i = int(scaled) # index of lower color
    frac = scaled - i # fraction between stops
    if i >= n:  # stay on last color
        return color_array[-1]
    r = int(color_array[i][0] + (color_array[i+1][0] - color_array[i][0]) * frac)
    g = int(color_array[i][1] + (color_array[i+1][1] - color_array[i][1]) * frac)
    b = int(color_array[i][2] + (color_array[i+1][2] - color_array[i][2]) * frac)
    return (r, g, b)

# ----------------- MAIN LOOP -----------------
running = True
distance = REST_DIST
holding = False
glitch = False
player_color = WHITE

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    dist, hold = read_sensor()
    if dist is not None:
        distance = dist
    if hold is not None:
        holding = hold

    # --------- PLAYER PADDLE CONTROL ----------
    if holding:
        target_y = HEIGHT - PADDLE_HEIGHT
        drag_speed = 0.2 
        player_y += (target_y - player_y) * drag_speed #drags paddle to bottom

        if abs(player_y - target_y) < 15:
            glitch = not glitch
            if glitch:
                player_y += -15
            else:
                player_y += 15

        launching = True

        # converts the pull distance to a value 0-1
        norm_pull = (REST_DIST - distance) / (REST_DIST - MIN_DIST)
        norm_pull = max(0, min(1, norm_pull)) # makes sure value doesn't go <0 or >1

        player_color = change_color(colors, norm_pull)
        
    else:
        if launching:
            if (norm_pull < 0.15):
                momentum = MIN_MOMENTUM + norm_pull
            else:
                momentum = ((1.8 ** norm_pull) - 1) * MAX_MOMENTUM #exponential scaling
            
            launching = False


    # Apply momentum
    if momentum > 0:
        player_y -= momentum
        momentum *= friction
        if player_y <= 0:
            player_y = 0
            momentum = -momentum * wall_slowing # reverse movement if player hits the top
    elif momentum < 0:
        player_y -= momentum
        momentum *= friction
        if player_y + PADDLE_HEIGHT >= HEIGHT:
            player_y = HEIGHT - PADDLE_HEIGHT
            momentum = -momentum * wall_slowing # reverse movement again if player hits the bottom

    # Clamp pos
    player_y = max(0, min(HEIGHT - PADDLE_HEIGHT, player_y))

    # --------- UPDATE BALL ----------
    ball_x += ball_dx
    ball_y += ball_dy

    # Bounce ball top/bottom
    if ball_y <= 0 or ball_y + BALL_SIZE >= HEIGHT:
        ball_dy *= -1

    # Paddle hits AI
    if (ball_x <= ai_x + PADDLE_WIDTH and
            ball_x >= ai_x and
            ai_y < ball_y + BALL_SIZE and
            ball_y < ai_y + PADDLE_HEIGHT):
        ball_dx = abs(ball_dx)  # ensure it goes right

    # Paddle hits player
    if (ball_x + BALL_SIZE >= player_x and
            ball_x <= player_x + PADDLE_WIDTH and
            player_y < ball_y + BALL_SIZE and
            ball_y < player_y + PADDLE_HEIGHT):
        ball_dx = -abs(ball_dx)  # ensure it goes left


    #updates scores
    if ball_x < 0:
        ai_score += 1
        reset_ball()
    if ball_x > WIDTH:
        player_score += 1
        reset_ball()

    # --------- UPDATE AI PADDLE ----------
    if ai_y + PADDLE_HEIGHT / 2 < ball_y:
        ai_y += ai_speed
    elif ai_y + PADDLE_HEIGHT / 2 > ball_y:
        ai_y -= ai_speed
    ai_y = max(0, min(HEIGHT - PADDLE_HEIGHT, ai_y))

    # --------- DRAW ----------
    screen.fill(BLACK)

    #paddles and ball
    pygame.draw.rect(screen, player_color, (player_x, player_y, PADDLE_WIDTH, PADDLE_HEIGHT))
    pygame.draw.rect(screen, WHITE, (ai_x, ai_y, PADDLE_WIDTH, PADDLE_HEIGHT))
    pygame.draw.ellipse(screen, WHITE, (ball_x, ball_y, BALL_SIZE, BALL_SIZE))

    # score
    score_text = font.render(f"{player_score}   {ai_score}", True, WHITE)
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 20))

    # print distance
    dist_text = font.render(f"Dist: {distance:.1f} cm", True, WHITE)
    screen.blit(dist_text, (20, HEIGHT - 40))

    pygame.display.flip()

pygame.quit()
ser.close()
