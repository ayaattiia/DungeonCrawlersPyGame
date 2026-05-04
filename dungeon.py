import pygame
import random

class Dungeon:
    def __init__(self, width=40, height=30, tile_size=20):
        self.width = width
        self.height = height
        self.tile_size = tile_size
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        self.rooms = []
        self.exit_pos = (0, 0)
        
        try:
            raw_exit = pygame.image.load("assets/exit.png").convert_alpha()
            self.exit_img = pygame.transform.scale(raw_exit, (40, 40))
        except:
            self.exit_img = None

    def generate(self):
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.rooms = []
        
        num_rooms = random.randint(6, 8)
        for _ in range(num_rooms):
            w = random.randint(8, 15)
            h = random.randint(7, 12)
            x = random.randint(1, self.width - w - 1)
            y = random.randint(1, self.height - h - 1)
            
            new_room = pygame.Rect(x, y, w, h)
            
            intersects = False
            for other_room in self.rooms:
                if new_room.colliderect(other_room.inflate(4, 4)):
                    intersects = True
                    break
            
            if not intersects:
                self.rooms.append(new_room)
                for ry in range(new_room.y, new_room.y + new_room.height):
                    for rx in range(new_room.x, new_room.x + new_room.width):
                        self.grid[ry][rx] = 1
        
        self.connect_rooms()
        
        ex, ey = self.rooms[-1].center
        self.grid[ey][ex] = 2 
        self.exit_pos = (ex, ey)

    def connect_rooms(self):
        for i in range(len(self.rooms) - 1):
            start_x, start_y = self.rooms[i].center
            end_x, end_y = self.rooms[i+1].center
            self.apply_wide_h_tunnel(start_x, end_x, start_y)
            self.apply_wide_v_tunnel(start_y, end_y, end_x)

    def apply_wide_h_tunnel(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for dy in [-1, 0, 1]:
                if 0 <= y + dy < self.height:
                    self.grid[y + dy][x] = 1

    def apply_wide_v_tunnel(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for dx in [-1, 0, 1]:
                if 0 <= x + dx < self.width:
                    self.grid[y][x + dx] = 1

    def draw(self, screen):
        for y in range(self.height):
            for x in range(self.width):
                color = (40, 40, 45) 
                if self.grid[y][x] >= 1: 
                    color = (150, 150, 150) 
                
                pygame.draw.rect(screen, color, 
                                (x * self.tile_size, y * self.tile_size, 
                                 self.tile_size, self.tile_size))
                
                if self.grid[y][x] == 2:
                    if self.exit_img:
                        draw_x = (x * self.tile_size) - (40 - self.tile_size) // 2
                        draw_y = (y * self.tile_size) - (40 - self.tile_size) // 2
                        screen.blit(self.exit_img, (draw_x, draw_y))
                    else:
                        pygame.draw.rect(screen, (0, 255, 0), 
                                        (x * self.tile_size, y * self.tile_size, 
                                         self.tile_size, self.tile_size))
                                    
    def get_spawn_pos(self):
        if not self.rooms: return (40, 40)
        tx, ty = self.rooms[0].center
        return (tx * self.tile_size, ty * self.tile_size)