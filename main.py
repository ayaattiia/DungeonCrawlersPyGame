import pygame
import sys
import random
from dungeon import Dungeon
from entities import Player, Enemy, Item
from ui import UI

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Dungeon Crawlers")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "MENU"
        
        self.score = 0
        self.floor = 1
        
        self.high_score = self.load_high_score()
        
        self.dungeon = Dungeon()
        self.dungeon.generate()
        self.enemies = []
        self.items = []
        self.spawn_entities()

        spawn_x, spawn_y = self.dungeon.get_spawn_pos()
        self.p1 = Player(spawn_x, spawn_y, "assets/player1.png", {
            'up': pygame.K_w, 'down': pygame.K_s, 
            'left': pygame.K_a, 'right': pygame.K_d
        })
        self.p2 = Player(spawn_x + 20, spawn_y, "assets/player2.png", {
            'up': pygame.K_UP, 'down': pygame.K_DOWN, 
            'left': pygame.K_LEFT, 'right': pygame.K_RIGHT
        })
        
        self.ui = UI()
        pygame.mixer.init()
        try:
            self.hit_sound = pygame.mixer.Sound("assets/hit.wav")
            self.potion_sound = pygame.mixer.Sound("assets/potion.wav")
            self.level_sound = pygame.mixer.Sound("assets/level_up.wav")
            self.game_over_sound = pygame.mixer.Sound("assets/game_over.wav")
        except:
            self.hit_sound = None
            self.potion_sound = None
            self.level_sound = None
            self.game_over_sound = None

    def load_high_score(self):
        try:
            with open("highscores.txt", "r") as f:
                content = f.read().strip()
                return int(content) if content else 0
        except (FileNotFoundError, ValueError):
            return 0 

    def save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            try:
                with open("highscores.txt", "w") as f:
                    f.write(str(self.high_score))
            except Exception as e:
                print(f"Could not save high score: {e}")

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if self.state == "MENU" and event.key == pygame.K_RETURN:
                    self.state = "PLAYING"

                if self.state == "PLAYING":
                    if event.key == pygame.K_SPACE and self.p1.alive:
                        if self.hit_sound: self.hit_sound.play()
                        killed = self.p1.attack(self.enemies)
                        for e in killed:
                            self.enemies.remove(e)
                            self.score += 50
                    
                    if event.key == pygame.K_RETURN and self.p2.alive:
                        if self.hit_sound: self.hit_sound.play()
                        killed = self.p2.attack(self.enemies)
                        for e in killed:
                            self.enemies.remove(e)
                            self.score += 50

                if event.key == pygame.K_r:
                    if self.state in ["PLAYING", "PAUSED"]:
                        self.state = "CONFIRM_RESTART"
                    elif self.state == "GAMEOVER":
                        saved_high = self.high_score
                        self.__init__()
                        self.high_score = saved_high
                        self.state = "PLAYING"

                if self.state == "CONFIRM_RESTART":
                    if event.key == pygame.K_y:
                        saved_high = self.high_score
                        self.__init__()
                        self.high_score = saved_high
                        self.state = "PLAYING"
                    elif event.key == pygame.K_n:
                        self.state = "PLAYING"

                if event.key == pygame.K_p and self.state in ["PLAYING", "PAUSED"]:
                    self.state = "PAUSED" if self.state == "PLAYING" else "PLAYING"

    def update(self):
        if self.state == "PLAYING":
            if self.p1.alive: self.p1.update(self.dungeon)
            if self.p2.alive: self.p2.update(self.dungeon)
            
            for enemy in self.enemies:
                enemy.update(self.dungeon, [self.p1, self.p2])
                if self.p1.alive and enemy.rect.colliderect(self.p1.rect):
                    self.p1.take_damage(0.5)
                if self.p2.alive and enemy.rect.colliderect(self.p2.rect):
                    self.p2.take_damage(0.5)

            for item in self.items[:]:
                if (self.p1.alive and self.p1.rect.colliderect(item.rect)) or \
                   (self.p2.alive and self.p2.rect.colliderect(item.rect)):
                    if self.potion_sound: self.potion_sound.play()
                    if self.p1.alive: self.p1.hp = min(100, self.p1.hp + 30)
                    if self.p2.alive: self.p2.hp = min(100, self.p2.hp + 30)
                    self.items.remove(item)

            active_players = [p for p in [self.p1, self.p2] if p.alive]
            for p in active_players:
                gx, gy = p.rect.centerx // self.dungeon.tile_size, p.rect.centery // self.dungeon.tile_size
                if 0 <= gy < self.dungeon.height and 0 <= gx < self.dungeon.width:
                    if self.dungeon.grid[gy][gx] == 2:
                        self.next_floor()
                        break 

            if not self.p1.alive and not self.p2.alive:
                self.save_high_score()
                if self.game_over_sound: self.game_over_sound.play()
                self.state = "GAMEOVER"    

    def draw(self):
        self.screen.fill((30, 30, 30))
        if self.state == "MENU":
            self.ui.draw_menu(self.screen, self.high_score)
        elif self.state in ["PLAYING", "PAUSED", "GAMEOVER","CONFIRM_RESTART"]:
            self.dungeon.draw(self.screen)
            for item in self.items: item.draw(self.screen)
            for enemy in self.enemies: enemy.draw(self.screen)
            self.p1.draw(self.screen)
            self.p2.draw(self.screen)
            self.ui.draw_hud(self.screen, self.p1, self.p2, self.score, self.floor)
            if self.state == "PAUSED": self.ui.draw_pause(self.screen)
            if self.state == "CONFIRM_RESTART": self.ui.draw_confirm_restart(self.screen)
            if self.state == "GAMEOVER": self.ui.draw_gameover(self.screen, self.score, self.high_score)
        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()
    
    def spawn_entities(self):
        self.enemies = []
        self.items = []
        ts = self.dungeon.tile_size
        for room in self.dungeon.rooms[1:]:
            for _ in range(random.randint(1, 3)):
                ex = random.randint(room.x, room.x + room.width - 1) * ts
                ey = random.randint(room.y, room.y + room.height - 1) * ts
                self.enemies.append(Enemy(ex, ey, "assets/enemy.png", speed=1 + (self.floor * 0.1)))
            if random.random() > 0.6:
                ix_px = random.randint(room.x + 1, room.x + room.width - 2) * ts
                iy_px = random.randint(room.y + 1, room.y + room.height - 2) * ts
                self.items.append(Item(ix_px, iy_px))

    def next_floor(self):
        self.floor += 1
        self.score += 200
        if self.level_sound:
            self.level_sound.play()
        self.save_high_score()
        self.dungeon.generate()
        spawn_x, spawn_y = self.dungeon.get_spawn_pos()
        self.p1.rect.topleft = (spawn_x, spawn_y)
        self.p2.rect.topleft = (spawn_x + 20, spawn_y)
        self.spawn_entities()

if __name__ == "__main__":
    game = Game()
    game.run()