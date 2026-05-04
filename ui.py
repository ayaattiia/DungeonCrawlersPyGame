import pygame

class UI:
    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 22, bold=True)
        self.large_font = pygame.font.SysFont("Arial", 64, bold=True)

    def draw_hud(self, screen, p1, p2, score, floor):
        info_text = self.font.render(f"FLOOR: {floor}   SCORE: {score}", True, (255, 255, 255))
        screen.blit(info_text, (400 - info_text.get_width() // 2, 15))

        pygame.draw.rect(screen, (50, 50, 50), (20, 15, 150, 20))
        if p1.alive:
            pygame.draw.rect(screen, (0, 100, 255), (20, 15, 1.5 * p1.hp, 20))
        p1_label = self.font.render("P1", True, (0, 100, 255))
        screen.blit(p1_label, (20, 40))

        pygame.draw.rect(screen, (50, 50, 50), (630, 15, 150, 20))
        if p2.alive:
            pygame.draw.rect(screen, (255, 50, 50), (630, 15, 1.5 * p2.hp, 20))
        p2_label = self.font.render("P2", True, (255, 50, 50))
        screen.blit(p2_label, (755, 40))

    def draw_pause(self, screen):
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150)) 
        screen.blit(overlay, (0,0))
        
        pause_text = self.large_font.render("PAUSED", True, (255, 255, 255))
        screen.blit(pause_text, (400 - pause_text.get_width() // 2, 250))
        
        retry_text = self.font.render("Press P to Resume", True, (200, 200, 200))
        screen.blit(retry_text, (400 - retry_text.get_width() // 2, 330))
    def draw_menu(self, screen, high_score):
        screen.fill((20, 20, 25))
        title = self.large_font.render("DUNGEON CRAWLERS", True, (255, 215, 0))
        screen.blit(title, (400 - title.get_width() // 2, 150))
        
        hs_text = self.font.render(f"ALL-TIME HIGH SCORE: {high_score}", True, (0, 255, 255))
        screen.blit(hs_text, (400 - hs_text.get_width() // 2, 250))
        
        start_text = self.font.render("Press ENTER to Start", True, (255, 255, 255))
        screen.blit(start_text, (400 - start_text.get_width() // 2, 350))
        
        controls = self.font.render("P1: WASD + Space | P2: Arrows + Enter", True, (150, 150, 150))
        screen.blit(controls, (400 - controls.get_width() // 2, 450))

    def draw_gameover(self, screen, score, high_score):
        go_text = self.large_font.render("GAME OVER", True, (255, 255, 255))
        screen.blit(go_text, (400 - go_text.get_width() // 2, 150))
        
        score_text = self.font.render(f"Final Score: {score}", True, (255, 255, 255))
        screen.blit(score_text, (400 - score_text.get_width() // 2, 250))

        if score >= high_score and score > 0:
            new_text = self.font.render("NEW HIGH SCORE!", True, (255, 215, 0))
            screen.blit(new_text, (400 - new_text.get_width() // 2, 300))
        
        retry_text = self.font.render("Press R to Restart or Q to Quit", True, (255, 255, 255))
        screen.blit(retry_text, (400 - retry_text.get_width() // 2, 400))
    
    def draw_confirm_restart(self, screen):
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0,0))
        
        pygame.draw.rect(screen, (50, 50, 50), (200, 200, 400, 200))
        pygame.draw.rect(screen, (255, 255, 255), (200, 200, 400, 200), 2)
        
        font = pygame.font.SysFont("Arial", 30, bold=True)
        text = font.render("RESTART GAME?", True, (255, 255, 255))
        subtext = font.render("Press 'Y' for Yes / 'N' for No", True, (200, 200, 200))
        
        screen.blit(text, (400 - text.get_width()//2, 250))
        screen.blit(subtext, (400 - subtext.get_width()//2, 310))