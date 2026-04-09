import pygame
import random
import sys
import os

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catch Me if You Can")

WHITE = (255,255,255)
BLACK = (0,0,0)
GRAY = (100,100,100)

clock = pygame.time.Clock()

background = pygame.image.load("mapadrian.png")
background = pygame.transform.scale(background,(WIDTH,HEIGHT))

directions = [
    "south","north","east","west",
    "south-east","south-west","north-east","north-west"
]

# =======================
# NINJA
# =======================

ninja_frames = {}
ninja_path = "ninja/animations/Running-1da7b348"

for direction in directions:
    frames = []
    path = os.path.join(ninja_path, direction)

    for i in range(8):
        img = pygame.image.load(
            os.path.join(path, f"frame_00{i}.png")
        ).convert_alpha()

        img = pygame.transform.scale(img,(70,70))
        frames.append(img)

    ninja_frames[direction] = frames

# =======================
# KNIGHT
# =======================

knight_frames = {}
knight_path = "knight/animations/Running-ea46b2a2"

for direction in directions:
    frames = []
    path = os.path.join(knight_path, direction)

    for i in range(6):
        img = pygame.image.load(
            os.path.join(path, f"frame_00{i}.png")
        ).convert_alpha()

        img = pygame.transform.scale(img,(70,70))
        frames.append(img)

    knight_frames[direction] = frames

# =======================
# ITEM
# =======================

heal_img = pygame.image.load("heal.png").convert_alpha()
heal_img = pygame.transform.scale(heal_img,(50,50))

booster_img = pygame.image.load("booster.png").convert_alpha()
booster_img = pygame.transform.scale(booster_img,(50,50))

# =======================
# CLASS
# =======================

class Character:
    def __init__(self,x,y,size,speed):
        self.x = x
        self.y = y
        self.size = size
        self.speed = speed


class Player(Character):

    def __init__(self,x,y):
        super().__init__(x,y,70,5)

        self.health = 100
        self.frames = ninja_frames
        self.direction = "south"
        self.frame_index = 0
        self.animation_speed = 0.25

    def move(self,keys):

        moving = False
        dx, dy = 0, 0

        if keys[pygame.K_RIGHT]:
            dx += 1
        if keys[pygame.K_LEFT]:
            dx -= 1
        if keys[pygame.K_DOWN]:
            dy += 1
        if keys[pygame.K_UP]:
            dy -= 1

        if dx != 0 or dy != 0:
            moving = True

            length = max((dx**2 + dy**2)**0.5, 1)
            dx /= length
            dy /= length

            self.x += dx * self.speed
            self.y += dy * self.speed

            if dx > 0 and dy > 0:
                self.direction = "south-east"
            elif dx < 0 and dy > 0:
                self.direction = "south-west"
            elif dx > 0 and dy < 0:
                self.direction = "north-east"
            elif dx < 0 and dy < 0:
                self.direction = "north-west"
            elif dx > 0:
                self.direction = "east"
            elif dx < 0:
                self.direction = "west"
            elif dy > 0:
                self.direction = "south"
            elif dy < 0:
                self.direction = "north"

        self.x = max(0,min(self.x,WIDTH-self.size))
        self.y = max(0,min(self.y,HEIGHT-self.size))

        return moving

    def draw(self,moving):

        current_frames = self.frames[self.direction]

        if moving:
            self.frame_index += self.animation_speed
            if self.frame_index >= len(current_frames):
                self.frame_index = 0
        else:
            self.frame_index = 0

        screen.blit(
            current_frames[int(self.frame_index)],
            (self.x,self.y)
        )


class Knight(Character):

    def __init__(self):
        x = random.randint(0,WIDTH-70)
        y = random.randint(0,HEIGHT-70)

        super().__init__(x,y,70,3.3)

        self.frames = knight_frames
        self.direction = "south"
        self.frame_index = 0
        self.animation_speed = 0.2

    def move_towards_player(self,player,knights):

        dx = player.x - self.x
        dy = player.y - self.y

        dist = max((dx**2 + dy**2)**0.5,1)

        dx /= dist
        dy /= dist

        if dx > 0 and dy > 0:
            self.direction = "south-east"
        elif dx < 0 and dy > 0:
            self.direction = "south-west"
        elif dx > 0 and dy < 0:
            self.direction = "north-east"
        elif dx < 0 and dy < 0:
            self.direction = "north-west"
        elif dx > 0:
            self.direction = "east"
        elif dx < 0:
            self.direction = "west"
        elif dy > 0:
            self.direction = "south"
        elif dy < 0:
            self.direction = "north"

        for other in knights:
            if other != self:
                ox = self.x - other.x
                oy = self.y - other.y
                d = max((ox**2 + oy**2)**0.5,1)

                if d < 60:
                    dx += ox/d
                    dy += oy/d

        dx += random.uniform(-0.2,0.2)
        dy += random.uniform(-0.2,0.2)

        self.x += dx*self.speed
        self.y += dy*self.speed

    def draw(self):

        current_frames = self.frames[self.direction]

        self.frame_index += self.animation_speed
        if self.frame_index >= len(current_frames):
            self.frame_index = 0

        screen.blit(
            current_frames[int(self.frame_index)],
            (self.x,self.y)
        )


class Item:

    def __init__(self,image,effect):
        self.size = 50
        self.image = image
        self.effect = effect
        self.respawn()

    def respawn(self):
        self.x = random.randint(0,WIDTH-self.size)
        self.y = random.randint(0,HEIGHT-self.size)

    def draw(self):
        screen.blit(self.image,(self.x,self.y))


# =======================
# FUNCTION
# =======================

def check_collision(a,b):
    return (
        a.x < b.x + b.size and
        a.x + a.size > b.x and
        a.y < b.y + b.size and
        a.y + a.size > b.y
    )


def draw_text(text,size,x,y):
    font = pygame.font.SysFont(None,size)
    img = font.render(text,True,WHITE)
    screen.blit(img,(x,y))


def countdown():
    screen.fill(BLACK)
    draw_text("GET READY",60,WIDTH//2-120,HEIGHT//2-100)
    pygame.display.update()
    pygame.time.delay(1000)

    for i in range(3,0,-1):
        screen.fill(BLACK)
        draw_text(str(i),100,WIDTH//2-20,HEIGHT//2-50)
        pygame.display.update()
        pygame.time.delay(1000)


# =======================
# MAIN
# =======================

def main():

    player = Player(WIDTH//2,HEIGHT//2)
    knights = [Knight() for _ in range(3)]

    items = [
        Item(heal_img,"heal"),
        Item(booster_img,"speed")
    ]

    spawn_timer = 0
    spawn_delay = 10000
    max_knights = 8

    speed_boost = False
    speed_timer = 0
    normal_speed = player.speed

    score = 0
    game_over = False
    paused = False
    moving = False

    continue_btn = pygame.Rect(WIDTH//2-100,HEIGHT//2-50,200,50)
    quit_btn = pygame.Rect(WIDTH//2-100,HEIGHT//2+20,200,50)
    restart_btn = pygame.Rect(WIDTH//2-100,HEIGHT//2,200,50)
    gameover_quit_btn = pygame.Rect(WIDTH//2-100,HEIGHT//2+70,200,50)

    countdown()

    while True:

        dt = clock.tick(60)
        screen.blit(background,(0,0))
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused

            if paused and event.type == pygame.MOUSEBUTTONDOWN:
                if continue_btn.collidepoint(mouse_pos):
                    paused = False
                if quit_btn.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

            if game_over and event.type == pygame.MOUSEBUTTONDOWN:
                if restart_btn.collidepoint(mouse_pos):
                    main()
                if gameover_quit_btn.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

        keys = pygame.key.get_pressed()

        if not game_over and not paused:

            moving = player.move(keys)

            spawn_timer += dt
            if spawn_timer > spawn_delay and len(knights) < max_knights:
                knights.append(Knight())
                spawn_timer = 0

            for k in knights:
                k.move_towards_player(player,knights)
                if check_collision(player,k):
                    player.health -= 1

            for item in items:
                if check_collision(player,item):

                    if item.effect == "heal":
                        player.health = min(player.health+20,100)

                    if item.effect == "speed":
                        player.speed = 8
                        speed_boost = True
                        speed_timer = pygame.time.get_ticks()

                    item.respawn()

            if speed_boost and pygame.time.get_ticks() - speed_timer > 5000:
                player.speed = normal_speed
                speed_boost = False

            if player.health <= 0:
                game_over = True

            score += 1

        player.draw(moving)

        for k in knights:
            k.draw()

        for item in items:
            item.draw()

        draw_text(f"Health: {player.health}",30,10,10)
        draw_text(f"Score: {score}",30,10,40)

        if paused:
            pygame.draw.rect(screen,GRAY,continue_btn)
            pygame.draw.rect(screen,GRAY,quit_btn)

            draw_text("CONTINUE",30,continue_btn.x+40,continue_btn.y+10)
            draw_text("QUIT",30,quit_btn.x+70,quit_btn.y+10)

        if game_over:
            draw_text("GAME OVER",60,WIDTH//2-150,HEIGHT//2-160)

            pygame.draw.rect(screen,GRAY,restart_btn)
            draw_text("RESTART",30,restart_btn.x+40,restart_btn.y+10)

            pygame.draw.rect(screen,GRAY,gameover_quit_btn)
            draw_text("QUIT",30,gameover_quit_btn.x+70,gameover_quit_btn.y+10)

        pygame.display.update()


if __name__ == "__main__":
    main()