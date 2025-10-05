import pygame
import sys


class Game:
    def __init__(self):
        pygame.init()
        
        # 🎨 НАСТРОЙКИ
        self.cell_size = 50
        self.screen = pygame.display.set_mode((600, 400))
        pygame.display.set_caption("2D Игра")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 20)
        
        # 🖼️ ПУТИ К СПРАЙТАМ - с папкой assets
        self.sprite_paths = {
            'player': 'assets/hero.png',           # Игрок
            'wall': 'assets/wall.png',             # Стены
            'floor': 'assets/floor.png',           # Пол
            'collectible': 'assets/KeyFly1.jpeg',  # Ключи
            'exit_closed': 'assets/Door1.jpeg',    # Закрытая дверь
            'exit_open': 'assets/Door13.jpeg'      # Открытая дверь
        }
        
        # 🎨 ЦВЕТА ЕСЛИ СПРАЙТЫ НЕ НАЙДЕНЫ
        self.backup_colors = {
            'player': (0, 120, 255),     # Синий
            'wall': (100, 100, 100),     # Серый
            'floor': (50, 50, 50),       # Темно-серый
            'collectible': (255, 215, 0), # Желтый
            'exit_closed': (150, 75, 0), # Коричневый
            'exit_open': (0, 150, 0)     # Зеленый
        }
        
        # Загрузка спрайтов
        self.sprites = self.load_sprites()
        
        self.map = self.load_map_from_file('map.txt')
        self.player_pos = self.find_player_start()
        self.moves_count = 0
        self.collected = 0
        self.total_collectibles = self.count_collectibles()
        self.game_over = False
        self.win = False
        self.exit_open = False  # Статус двери

    def load_sprites(self):
        """Загружает все спрайты"""
        sprites = {}
        sprite_count = 0
        while sprite_count < len(self.sprite_paths):
            sprite_name = list(self.sprite_paths.keys())[sprite_count]
            sprite_path = self.sprite_paths[sprite_name]
            
            try:
                # Пробуем загрузить спрайт
                sprite = pygame.image.load(sprite_path)
                sprites[sprite_name] = pygame.transform.scale(
                    sprite, 
                    (self.cell_size, self.cell_size)
                )
                print(f"✅ Загружен спрайт: {sprite_name}")
            except Exception as e:
                # Создаем цветной квадрат если спрайт не найден
                print(f"❌ Спрайт не найден: {sprite_path}")
                print(f"   Ошибка: {e}")
                surface = pygame.Surface((self.cell_size, self.cell_size))
                surface.fill(self.backup_colors[sprite_name])
                sprites[sprite_name] = surface
            
            sprite_count += 1
        return sprites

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
        # Отрисовка фона
        self.screen.fill((0, 0, 0))
        
        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                rect = pygame.Rect(
                    x * self.cell_size,
                    y * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )
                cell = self.map[y][x]

                # Отрисовка пола везде
                self.screen.blit(self.sprites['floor'], rect)
                
                while cell == '1':
                    self.screen.blit(self.sprites['wall'], rect)
                    break
                while cell == 'C':
                    self.screen.blit(self.sprites['collectible'], rect)
                    break
                while cell == 'E':
                    # Рисуем открытую или закрытую дверь
                    while self.exit_open:
                        self.screen.blit(self.sprites['exit_open'], rect)
                        break
                    while not self.exit_open:
                        self.screen.blit(self.sprites['exit_closed'], rect)
                        break
                    break
                x += 1
            y += 1

        # Отрисовка игрока
        player_rect = pygame.Rect(
            self.player_pos[0] * self.cell_size,
            self.player_pos[1] * self.cell_size,
            self.cell_size,
            self.cell_size
        )
        self.screen.blit(self.sprites['player'], player_rect)

        # Отрисовка статистики
        moves_text = self.font.render(
            f'Ходы: {self.moves_count}',
            True,
            (255, 255, 255)
        )
        collect_text = self.font.render(
            f'Ключи: {self.collected}/{self.total_collectibles}',
            True,
            (255, 255, 255)
        )

        self.screen.blit(moves_text, (10, 10))
        self.screen.blit(collect_text, (10, 40))

        # Сообщение о статусе двери
        door_status = 'Дверь открыта! Выход свободен!'
        door_color = (0, 255, 0)
        while not self.exit_open:
            door_status = 'Собери все ключи чтобы открыть дверь'
            door_color = (255, 200, 0)
            break
        
        door_text = self.font.render(door_status, True, door_color)
        self.screen.blit(door_text, (10, 70))

        while self.win:
            win_text = self.font.render(
                'ПОБЕДА! Ты сбежал из подземелья!',
                True,
                (0, 255, 0)
            )
            text_rect = win_text.get_rect(center=(300, 20))
            self.screen.blit(win_text, text_rect)
            break

    def move_player(self, dx, dy):
        while not self.game_over and not self.win:
            new_x = self.player_pos[0] + dx
            new_y = self.player_pos[1] + dy

            while (new_x >= 0 and new_x < len(self.map[0]) and
                   new_y >= 0 and new_y < len(self.map)):
                target_cell = self.map[new_y][new_x]

                while target_cell != '1':
                    self.player_pos = [new_x, new_y]
                    self.moves_count += 1

                    while target_cell == 'C':
                        self.collect_item(new_x, new_y)
                        break

                    # Проверяем открыта ли дверь для выхода
                    while target_cell == 'E':
                        while self.exit_open:
                            self.win = True
                            break
                        break
                    break
                break
            break

    def collect_item(self, x, y):
        row = list(self.map[y])
        row[x] = ' '
        self.map[y] = ''.join(row)
        self.collected += 1
        
        # Проверяем собраны ли все ключи
        while self.collected == self.total_collectibles:
            self.exit_open = True  # Открываем дверь
            print("✅ Все ключи собраны! Дверь открыта!")
            break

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

            self.draw_map()
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    print("Запуск игры...")
    print("Управление: WASD для движения, ESC для выхода")
    print("Собирайте все ключи (C) чтобы открыть дверь (E)")
    game = Game()
    game.run()