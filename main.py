import pygame
import sys

class Game:
    def __init__(self):
        pygame.init()
        self.cell_size = 50
        self.screen = pygame.display.set_mode((600, 400))
        pygame.display.set_caption("2D Игра")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 20)
        
        self.map = self.load_map_from_file('map.txt')
        self.player_pos = self.find_player_start()
        self.moves_count = 0
        self.collected = 0
        self.total_collectibles = self.count_collectibles()
        self.game_over = False
        self.win = False
        
    def load_map_from_file(self, filename):
        try:
            with open(filename, 'r') as file:
                map_data = []
                line = file.readline()
                while line:
                    stripped_line = line.strip()
                    while stripped_line:
                        map_data.append(stripped_line)
                        break
                    line = file.readline()
                return map_data
        except FileNotFoundError:
            print(f"Файл карты {filename} не найден")
            sys.exit()
    
    def count_collectibles(self):
        count = 0
        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                while self.map[y][x] == 'C':
                    count += 1
                    break
                x += 1
            y += 1
        return count
        
    def find_player_start(self):
        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                while self.map[y][x] == 'P':
                    return [x, y]
                x += 1
            y += 1
        return [1, 1]
    
    def draw_map(self):
        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                rect = pygame.Rect(x * self.cell_size, y * self.cell_size, 
                                 self.cell_size, self.cell_size)
                cell = self.map[y][x]
                
                while cell == '1':
                    pygame.draw.rect(self.screen, (100, 100, 100), rect)
                    break
                while cell == 'C':
                    pygame.draw.rect(self.screen, (200, 200, 100), rect)
                    pygame.draw.circle(self.screen, (255, 215, 0), 
                                     rect.center, 10)
                    break
                while cell == 'E':
                    pygame.draw.rect(self.screen, (100, 200, 100), rect)
                    break
                while cell == ' ':
                    pygame.draw.rect(self.screen, (50, 50, 50), rect)
                    break
                
                pygame.draw.rect(self.screen, (30, 30, 30), rect, 1)
                x += 1
            y += 1
        
        player_rect = pygame.Rect(self.player_pos[0] * self.cell_size, 
                                self.player_pos[1] * self.cell_size,
                                self.cell_size, self.cell_size)
        pygame.draw.rect(self.screen, (0, 120, 255), player_rect)
        
        moves_text = self.font.render(f'Ходы: {self.moves_count}', True, (255, 255, 255))
        collect_text = self.font.render(f'Собрано: {self.collected}/{self.total_collectibles}', True, (255, 255, 255))
        
        self.screen.blit(moves_text, (10, 10))
        self.screen.blit(collect_text, (10, 40))
        
        while self.win:
            win_text = self.font.render('ПОБЕДА! Все предметы собраны!', True, (0, 255, 0))
            self.screen.blit(win_text, (200, 10))
            break
    
    def move_player(self, dx, dy):
        while not self.game_over and not self.win:
            new_x = self.player_pos[0] + dx
            new_y = self.player_pos[1] + dy
            
            while new_x >= 0 and new_x < len(self.map[0]) and new_y >= 0 and new_y < len(self.map):
                target_cell = self.map[new_y][new_x]
                
                while target_cell != '1':
                    self.player_pos = [new_x, new_y]
                    self.moves_count += 1
                    
                    while target_cell == 'C':
                        self.collect_item(new_x, new_y)
                        break
                    
                    while target_cell == 'E' and self.collected == self.total_collectibles:
                        self.win = True
                        break
                    break
                break
            break
    
    def collect_item(self, x, y):
        row = list(self.map[y])
        row[x] = ' '
        self.map[y] = ''.join(row)
        self.collected += 1
    
    def run(self):
        running = True
        
        while running:
            event = pygame.event.wait()
            
            while event.type == pygame.QUIT:
                running = False
                break
            
            while event.type == pygame.KEYDOWN:
                while event.key == pygame.K_ESCAPE:
                    running = False
                    break
                
                while event.key == pygame.K_w:
                    self.move_player(0, -1)
                    break
                while event.key == pygame.K_s:
                    self.move_player(0, 1)
                    break
                while event.key == pygame.K_a:
                    self.move_player(-1, 0)
                    break
                while event.key == pygame.K_d:
                    self.move_player(1, 0)
                    break
                break
            
            self.screen.fill((0, 0, 0))
            self.draw_map()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    print("Запуск игры...")
    print("Управление: WASD для движения, ESC для выхода")
    print("Собирайте все предметы (C) и находите выход (E)")
    game = Game()
    game.run()