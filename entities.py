import pygame
import math
import random

class Player:
    def __init__(self, x, y, image_path, controls):
        try:
            is_jpg = image_path.lower().endswith('.jpg') or image_path.lower().endswith('.jpeg')
            raw_image = pygame.image.load(image_path)
            if is_jpg:
                raw_image.set_colorkey((255, 255, 255))
                self.image = raw_image.convert()
            else:
                self.image = raw_image.convert_alpha()
            self.image = pygame.transform.scale(self.image, (32, 32))
        except Exception as e:
            print(f"Error loading player image: {e}")
            self.image = pygame.Surface((32, 32))
            self.image.fill((0, 0, 255)) 

        self.rect = pygame.Rect(x, y, 16, 16)
        self.controls = controls
        self.speed = 3
        self.hp = 100
        self.max_hp = 100
        self.alive = True

    def move(self, dx, dy, dungeon):
        self.rect.x += dx
        if self.check_collision(dungeon): self.rect.x -= dx
        self.rect.y += dy
        if self.check_collision(dungeon): self.rect.y -= dy

    def check_collision(self, dungeon):
        corners = [self.rect.topleft, self.rect.topright, self.rect.bottomleft, self.rect.bottomright]
        for (px, py) in corners:
            gx, gy = px // dungeon.tile_size, py // dungeon.tile_size
            if gy < 0 or gy >= dungeon.height or gx < 0 or gx >= dungeon.width or dungeon.grid[gy][gx] == 0:
                return True
        return False

    def update(self, dungeon):
        if not self.alive: return
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[self.controls['up']]: dy = -self.speed
        if keys[self.controls['down']]: dy = self.speed
        if keys[self.controls['left']]: dx = -self.speed
        if keys[self.controls['right']]: dx = self.speed
        if dx != 0 or dy != 0: self.move(dx, dy, dungeon)

    def attack(self, enemies):
        hitbox = self.rect.inflate(50, 50) 
        killed = []
        for enemy in enemies:
            if hitbox.colliderect(enemy.rect):
                enemy.hp -= 10
                if enemy.hp <= 0:
                    killed.append(enemy)
        return killed

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def draw(self, screen):
        if self.alive:
            draw_x = self.rect.x - (32 - self.rect.width) // 2
            draw_y = self.rect.y - (32 - self.rect.height) // 2
            screen.blit(self.image, (draw_x, draw_y))

class Enemy:
    def __init__(self, x, y, image_path, speed=2): 
        try:
            raw_image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(raw_image, (36, 36))
        except Exception as e:
            print(f"Error loading enemy image: {e}")
            self.image = pygame.Surface((36, 36))
            self.image.fill((150, 0, 0))
            
        self.rect = pygame.Rect(x, y, 18, 18)
        self.speed = speed
        self.hp = 20
        self.damage = 5
        self.move_timer = 0
        self.direction = [0, 0]

    def update(self, dungeon, players):
        target = None
        min_dist = 200
        for p in players:
            if p.alive:
                dist = math.hypot(p.rect.x - self.rect.x, p.rect.y - self.rect.y)
                if dist < min_dist:
                    min_dist = dist
                    target = p

        if target:
            dx = 1 if target.rect.x > self.rect.x else -1
            dy = 1 if target.rect.y > self.rect.y else -1
            self.move(dx * self.speed, dy * self.speed, dungeon)
        else:
            if pygame.time.get_ticks() > self.move_timer:
                self.direction = [random.choice([-1, 0, 1]), random.choice([-1, 0, 1])]
                self.move_timer = pygame.time.get_ticks() + 1000
            self.move(self.direction[0], self.direction[1], dungeon)

    def move(self, dx, dy, dungeon):
        self.rect.x += dx
        if self.check_collision(dungeon): self.rect.x -= dx
        self.rect.y += dy
        if self.check_collision(dungeon): self.rect.y -= dy

    def check_collision(self, dungeon):
        corners = [self.rect.topleft, self.rect.topright, self.rect.bottomleft, self.rect.bottomright]
        for (px, py) in corners:
            gx, gy = px // dungeon.tile_size, py // dungeon.tile_size
            if gy < 0 or gy >= dungeon.height or gx < 0 or gx >= dungeon.width or dungeon.grid[gy][gx] == 0:
                return True
        return False

    def draw(self, screen):
        draw_x = self.rect.x - (36 - self.rect.width) // 2
        draw_y = self.rect.y - (36 - self.rect.height) // 2
        screen.blit(self.image, (draw_x, draw_y))

class Item:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 20, 20)
        try:
            raw_img = pygame.image.load("assets/potion.png").convert_alpha()
            self.image = pygame.transform.scale(raw_img, (32, 32))
        except:
            self.image = None

    def draw(self, screen):
        if self.image:
            draw_x = self.rect.x - (32 - self.rect.width) // 2
            draw_y = self.rect.y - (32 - self.rect.height) // 2
            screen.blit(self.image, (draw_x, draw_y))
        else:
            pygame.draw.rect(screen, (255, 255, 0), self.rect)