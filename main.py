import pygame
import sys


class Game:
    def __init__(self):
        pygame.init()

        self.cell_size = 80
        self.map = self.load_map_from_file("map.txt")
        self.map_width = 12
        self.map_height = 8
        if self.map:
            self.map_width = len(self.map[0])
            self.map_height = len(self.map)
        self.screen_width = self.map_width * self.cell_size
        self.screen_height = self.map_height * self.cell_size + 100
        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height)
            )
        pygame.display.set_caption("2D Игра")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 20)

        self.sprite_paths = {
            "player_walk_down": "assets/hero_d.png",
            "player_walk_up": "assets/hero_up.png",
            "player_walk_left": "assets/hero_l.png",
            "player_walk_right": "assets/hero_r.png",
            "player_idle": "assets/hero_stay.png",
            "enemy_walk_left": "assets/goblin_l.png",
            "enemy_walk_right": "assets/goblin_r.png",
            "enemy_walk_up": "assets/goblin_up.png",
            "enemy_walk_down": "assets/goblin_d.png",
            "wall": "assets/wall.png",
            "floor": "assets/WOOD_1C.PNG",
            "collectible": "assets/KeyFly1.png",
            "exit_closed": "assets/Door1.png",
            "exit_open": "assets/Door13.png",
        }

        self.player_animation_frame = 0
        self.enemy_animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 10
        self.player_is_moving = False
        self.player_direction = "down"

        self.sprites = self.load_sprites()
        self.enemy_directions = []
        self.player_pos = self.find_player_start()
        self.enemies = self.find_enemies()
        self.moves_count = 0
        self.collected = 0
        self.total_collectibles = self.count_collectibles()
        self.game_over = False
        self.win = False
        self.exit_open = False
        self.enemy_timer = 0
        self.move_anim_timer = 0
        self.move_repeat_delay = 25
        self.move_hold_timer = 0
        self.enemy_move_delay = 45

    def load_sprites(self):
        sprites = {}
        sprite_names = list(self.sprite_paths.keys())
        i = 0
        while i < len(sprite_names):
            sprite_name = sprite_names[i]
            sprite_path = self.sprite_paths[sprite_name]
            try:
                sprite_sheet = pygame.image.load(sprite_path)

                if "player_" in sprite_name or "enemy_" in sprite_name:
                    sheet_w = sprite_sheet.get_width()
                    sheet_h = sprite_sheet.get_height()
                    is_sheet = sheet_w >= sheet_h * 2

                    if not is_sheet or sprite_name == "player_idle":
                        scaled_sprite = pygame.Surface(
                            (self.cell_size, self.cell_size), pygame.SRCALPHA
                        )
                        sprite_ratio = sheet_w / sheet_h

                        if sprite_name == "player_idle":
                            scale_factor = 0.8
                        else:
                            scale_factor = 1
                        if sprite_ratio > 1:
                            new_width = int(self.cell_size * scale_factor)
                            new_height = int(new_width / sprite_ratio)
                        else:
                            new_height = int(self.cell_size * scale_factor)
                            new_width = int(new_height * sprite_ratio)

                        scaled_img = pygame.transform.smoothscale(
                            sprite_sheet, (new_width, new_height)
                        )
                        x_offset = (self.cell_size - new_width) // 2
                        y_offset = (self.cell_size - new_height) // 2
                        scaled_sprite.blit(scaled_img, (x_offset, y_offset))
                        sprites[sprite_name] = [scaled_sprite]
                    else:
                        frame_count = sheet_w // sheet_h
                        if frame_count < 1:
                            frame_count = 1
                        frames = []
                        frame_width = sheet_w // frame_count
                        frame_index = 0
                        while frame_index < frame_count:
                            frame_rect = pygame.Rect(
                                frame_index * frame_width,
                                0,
                                frame_width,
                                sheet_h,
                            )
                            frame_surface = sprite_sheet.subsurface(frame_rect)
                            scaled_frame = pygame.Surface(
                                (self.cell_size, self.cell_size),
                                pygame.SRCALPHA
                            )
                            frame_ratio = frame_width / sheet_h

                            if frame_ratio > 1:
                                new_width = self.cell_size
                                new_height = int(self.cell_size / frame_ratio)
                            else:
                                new_height = self.cell_size
                                new_width = int(self.cell_size * frame_ratio)

                            scaled_img = pygame.transform.smoothscale(
                                frame_surface, (new_width, new_height)
                            )
                            x_offset = (self.cell_size - new_width) // 2
                            y_offset = (self.cell_size - new_height) // 2
                            scaled_frame.blit(scaled_img, (x_offset, y_offset))
                            frames.append(scaled_frame)
                            frame_index += 1
                        sprites[sprite_name] = frames
                else:
                    scaled_sprite = pygame.Surface(
                        (self.cell_size, self.cell_size), pygame.SRCALPHA
                    )
                    sprite_ratio = (
                        sprite_sheet.get_width() / sprite_sheet.get_height()
                    )

                    if sprite_ratio > 1:
                        new_width = self.cell_size
                        new_height = int(self.cell_size / sprite_ratio)
                    else:
                        new_height = self.cell_size
                        new_width = int(self.cell_size * sprite_ratio)

                    scaled_img = pygame.transform.smoothscale(
                        sprite_sheet, (new_width, new_height)
                    )
                    x_offset = (self.cell_size - new_width) // 2
                    y_offset = (self.cell_size - new_height) // 2
                    scaled_sprite.blit(scaled_img, (x_offset, y_offset))
                    sprites[sprite_name] = scaled_sprite

            except Exception:
                print("Спрайт отсутствует:", sprite_path)
                pygame.quit()
                sys.exit()
            i += 1
        return sprites

    def load_map_from_file(self, filename):
        try:
            with open(filename, "r") as file:
                map_data = []
                line = file.readline()
                while line:
                    stripped_line = line.strip()
                    if stripped_line:
                        map_data.append(stripped_line)
                    line = file.readline()
                return map_data
        except FileNotFoundError:
            print(f"Файл карты {filename} не найден")
            sys.exit()

    def find_enemies(self):
        enemies = []
        self.enemy_directions = []
        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                if self.map[y][x] == "X":
                    enemies.append(
                        {
                            "x": x,
                            "y": y,
                            "start_x": x,
                            "start_y": y,
                            "direction": "right",
                            "move_pattern": [(1, 0), (0, 1), (-1, 0), (0, -1)],
                            "pattern_index": 0,
                            "max_steps": 1,
                        }
                    )
                    self.enemy_directions.append("right")
                    row = list(self.map[y])
                    row[x] = " "
                    self.map[y] = "".join(row)
                x += 1
            y += 1
        return enemies

    def count_collectibles(self):
        count = 0
        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                if self.map[y][x] == "C":
                    count += 1
                x += 1
            y += 1
        return count

    def find_player_start(self):
        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                if self.map[y][x] == "P":
                    return [x, y]
                x += 1
            y += 1
        return [1, 1]

    def move_enemies(self):
        if self.game_over or self.win:
            return

        self.enemy_timer += 1
        if self.enemy_timer >= self.enemy_move_delay:
            i = 0
            while i < len(self.enemies):
                enemy = self.enemies[i]
                dx, dy = enemy["move_pattern"][enemy["pattern_index"]]
                new_x = enemy["x"] + dx
                new_y = enemy["y"] + dy

                if dx == 1:
                    self.enemy_directions[i] = "right"
                elif dx == -1:
                    self.enemy_directions[i] = "left"
                elif dy == 1:
                    self.enemy_directions[i] = "down"
                elif dy == -1:
                    self.enemy_directions[i] = "up"

                can_move = False
                if (0 <= new_x < len(self.map[0]) and
                        0 <= new_y < len(self.map)):
                    target_cell = self.map[new_y][new_x]
                    if (
                        target_cell != "1"
                        and target_cell != "E"
                        and abs(new_x - enemy["start_x"]) <= 1
                        and abs(new_y - enemy["start_y"]) <= 1
                    ):
                        can_move = True

                if can_move:
                    enemy["x"] = new_x
                    enemy["y"] = new_y

                enemy["pattern_index"] = (enemy["pattern_index"] + 1) % 4
                i += 1

            self.enemy_timer = 0

    def check_enemy_collision(self):
        i = 0
        while i < len(self.enemies):
            enemy = self.enemies[i]
            if (enemy["x"] == self.player_pos[0] and
                    enemy["y"] == self.player_pos[1]):
                self.game_over = True
                break
            i += 1

    def draw_map(self):
        self.screen.fill((0, 0, 0))

        if self.game_over:
            game_over_text = self.font.render(
                "ВЫ ПРОИГРАЛИ!", True, (255, 0, 0)
                )
            text_rect = game_over_text.get_rect(
                center=(self.screen_width // 2, self.screen_height // 2)
            )
            self.screen.blit(game_over_text, text_rect)
            return

        if self.win:
            win_text = self.font.render("ВЫ ВЫИГРАЛИ!", True, (0, 255, 0))
            text_rect = win_text.get_rect(
                center=(self.screen_width // 2, self.screen_height // 2)
            )
            self.screen.blit(win_text, text_rect)
            return

        y = 0
        while y < len(self.map):
            x = 0
            while x < len(self.map[y]):
                rect = pygame.Rect(
                    x * self.cell_size,
                    y * self.cell_size + 100,
                    self.cell_size,
                    self.cell_size,
                )
                cell = self.map[y][x]

                self.screen.blit(self.sprites["floor"], rect)
                if cell == "1":
                    self.screen.blit(self.sprites["wall"], rect)
                elif cell == "C":
                    self.screen.blit(self.sprites["collectible"], rect)
                elif cell == "E":
                    if self.exit_open:
                        self.screen.blit(self.sprites["exit_open"], rect)
                    else:
                        self.screen.blit(self.sprites["exit_closed"], rect)
                x += 1
            y += 1

        i = 0
        while i < len(self.enemies):
            if i < len(self.enemy_directions):
                enemy_direction = self.enemy_directions[i]
                enemy_sprite_key = "enemy_walk_" + enemy_direction
                enemy_frames = self.sprites[enemy_sprite_key]
                current_frame_index = (
                    self.enemy_animation_frame % len(enemy_frames)
                )
                current_sprite = enemy_frames[current_frame_index]

                enemy_rect = pygame.Rect(
                    self.enemies[i]["x"] * self.cell_size,
                    self.enemies[i]["y"] * self.cell_size + 100,
                    self.cell_size,
                    self.cell_size,
                )
                self.screen.blit(current_sprite, enemy_rect)
            i += 1

        if self.player_is_moving:
            animation_key = "player_walk_" + self.player_direction
        else:
            animation_key = "player_idle"

        animation_frames = self.sprites[animation_key]
        current_frame_index = (
             self.player_animation_frame % len(animation_frames)
             )
        current_sprite = animation_frames[current_frame_index]

        player_rect = pygame.Rect(
            self.player_pos[0] * self.cell_size,
            self.player_pos[1] * self.cell_size + 100,
            self.cell_size,
            self.cell_size,
        )
        self.screen.blit(current_sprite, player_rect)

        self.draw_interface()

    def draw_interface(self):
        interface_rect = pygame.Rect(0, 0, self.screen_width, 100)
        pygame.draw.rect(self.screen, (30, 30, 30), interface_rect)
        pygame.draw.line(
            self.screen, (100, 100, 100), (0, 100), (self.screen_width, 100), 2
        )

        moves_text = self.font.render(
            "Ходы: " + str(self.moves_count), True, (255, 255, 255)
        )
        collect_text = self.font.render(
            f"Ключи: {self.collected}/{self.total_collectibles}",
            True,
            (255, 255, 255),
        )

        self.screen.blit(moves_text, (20, 20))
        self.screen.blit(collect_text, (20, 50))

        if not self.win:
            if self.exit_open:
                door_status = "Дверь открыта! Выход свободен!"
                door_color = (0, 255, 0)
            else:
                door_status = "Собери все ключи чтобы открыть дверь"
                door_color = (255, 200, 0)

            door_text = self.font.render(door_status, True, door_color)
            self.screen.blit(door_text, (200, 35))

    def move_player(self, dx, dy):
        if self.game_over or self.win:
            return

        new_x = self.player_pos[0] + dx
        new_y = self.player_pos[1] + dy

        if dx == 1:
            self.player_direction = "right"
        elif dx == -1:
            self.player_direction = "left"
        elif dy == 1:
            self.player_direction = "down"
        elif dy == -1:
            self.player_direction = "up"

        self.player_is_moving = True

        if 0 <= new_x < len(self.map[0]) and 0 <= new_y < len(self.map):
            target_cell = self.map[new_y][new_x]

            if target_cell != "1":
                self.player_pos = [new_x, new_y]
                self.moves_count += 1
                self.move_anim_timer = 10

                if target_cell == "C":
                    self.collect_item(new_x, new_y)

                if target_cell == "E" and self.exit_open:
                    self.win = True
                    self.player_is_moving = False
                    self.move_anim_timer = 0
                    self.move_hold_timer = 0

    def collect_item(self, x, y):
        row = list(self.map[y])
        row[x] = " "
        self.map[y] = "".join(row)
        self.collected += 1

        if self.collected == self.total_collectibles:
            self.exit_open = True

    def run(self):
        running = True

        while running:
            self.animation_timer += 1
            if self.animation_timer >= self.animation_speed:
                self.player_animation_frame += 1
                self.enemy_animation_frame += 1
                self.animation_timer = 0

            events = pygame.event.get()
            ev_i = 0
            just_moved = False
            while ev_i < len(events):
                event = events[ev_i]
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif not self.game_over and not self.win:
                        if event.key == pygame.K_w:
                            self.move_player(0, -1)
                            just_moved = True
                            self.move_hold_timer = self.move_repeat_delay
                        elif event.key == pygame.K_s:
                            self.move_player(0, 1)
                            just_moved = True
                            self.move_hold_timer = self.move_repeat_delay
                        elif event.key == pygame.K_a:
                            self.move_player(-1, 0)
                            just_moved = True
                            self.move_hold_timer = self.move_repeat_delay
                        elif event.key == pygame.K_d:
                            self.move_player(1, 0)
                            just_moved = True
                            self.move_hold_timer = self.move_repeat_delay
                ev_i += 1

            if not self.game_over and not self.win:
                pressed = pygame.key.get_pressed()
                any_move_pressed = False
                if (
                    pressed[pygame.K_w]
                    or pressed[pygame.K_s]
                    or pressed[pygame.K_a]
                    or pressed[pygame.K_d]
                ):
                    any_move_pressed = True
                    if self.move_hold_timer > 0:
                        self.move_hold_timer -= 1
                    elif not just_moved:
                        if pressed[pygame.K_w]:
                            self.move_player(0, -1)
                        elif pressed[pygame.K_s]:
                            self.move_player(0, 1)
                        elif pressed[pygame.K_a]:
                            self.move_player(-1, 0)
                        elif pressed[pygame.K_d]:
                            self.move_player(1, 0)
                        self.move_hold_timer = self.move_repeat_delay

                if self.move_anim_timer > 0 or any_move_pressed:
                    self.player_is_moving = True
                    if self.move_anim_timer > 0:
                        self.move_anim_timer -= 1
                else:
                    self.player_is_moving = False

            if not self.game_over and not self.win:
                self.move_enemies()
                self.check_enemy_collision()

            self.draw_map()
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    print("Запуск игры...")
    print("Управление: WASD для движения, ESC для выхода")
    print("Собирайте все ключи (C) чтобы открыть дверь (E)")
    print("Остерегайтесь врагов (X)!")
    game = Game()
    game.run()
