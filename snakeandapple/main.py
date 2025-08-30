import pygame
from pygame.locals import *
import random

# --- CONFIGURATION CONSTANTS ---
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
BLOCK_SIZE = 40

# --- COLORS ---
WHITE = (255, 255, 255)
FONT_COLOR = (200, 200, 200)

# NOTE: The Apple and Snake classes remain the same as the previous version.
# They are included here so the code is complete and runnable.

class Apple:
    def __init__(self, apple_image):
        self.image = apple_image
        self.x = 0
        self.y = 0
        self.move()

    def draw(self, surface):
        surface.blit(self.image, (self.x, self.y))

    def move(self):
        self.x = random.randint(0, (SCREEN_WIDTH // BLOCK_SIZE) - 1) * BLOCK_SIZE
        self.y = random.randint(0, (SCREEN_HEIGHT // BLOCK_SIZE) - 1) * BLOCK_SIZE

class Snake:
    def __init__(self, block_image, length=1):
        self.image = block_image
        self.direction = 'down'
        self.length = length
        start_x = (SCREEN_WIDTH // BLOCK_SIZE) // 2 * BLOCK_SIZE
        start_y = (SCREEN_HEIGHT // BLOCK_SIZE) // 2 * BLOCK_SIZE
        self.x = [start_x] * length
        self.y = [start_y] * length

    def set_direction(self, new_direction):
        if new_direction == 'left' and self.direction != 'right': self.direction = 'left'
        elif new_direction == 'right' and self.direction != 'left': self.direction = 'right'
        elif new_direction == 'up' and self.direction != 'down': self.direction = 'up'
        elif new_direction == 'down' and self.direction != 'up': self.direction = 'down'

    def walk(self):
        for i in range(self.length - 1, 0, -1):
            self.x[i] = self.x[i-1]
            self.y[i] = self.y[i-1]
        if self.direction == 'left': self.x[0] -= BLOCK_SIZE
        if self.direction == 'right': self.x[0] += BLOCK_SIZE
        if self.direction == 'up': self.y[0] -= BLOCK_SIZE
        if self.direction == 'down': self.y[0] += BLOCK_SIZE

    def draw(self, surface):
        for i in range(self.length):
            surface.blit(self.image, (self.x[i], self.y[i]))

    def increase_length(self):
        self.length += 1
        self.x.append(self.x[-1])
        self.y.append(self.y[-1])


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        pygame.display.set_caption("Snake Game")
        self.surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        # --- Define Themes ---
        self.themes = [
            {'name': 'Classic', 'background': 'resources/background.jpg', 'apple': 'resources/apple.jpg', 'snake': 'resources/block.jpg'},
            # NOTE: You must create these image files for the second theme to work!
            {'name': 'Forest', 'background': 'resources/background_forest.jpg', 'apple': 'resources/apple.jpg', 'snake': 'resources/block_forest.jpg'}
        ]

        # --- State and Settings Variables ---
        self.game_state = 'main_menu'
        self.sound_enabled = True
        self.current_theme_index = 0
        
        self.load_assets() # Load initial assets
        self.reset() # Set initial game values

    def load_assets(self):
        # Load assets based on the current theme
        theme = self.themes[self.current_theme_index]
        self.background_image = pygame.image.load(theme['background']).convert()
        self.apple_image = pygame.image.load(theme['apple']).convert_alpha()
        self.snake_block_image = pygame.image.load(theme['snake']).convert()
        
        # Load sounds
        try: self.crash_sound = pygame.mixer.Sound("resources/crash.mp3")
        except: self.crash_sound = pygame.mixer.Sound("resources/Sad Violin (the Meme One) Sound Effects Download - MobCup.Com.Co.mp3")
        self.ding_sound = pygame.mixer.Sound("resources/ding.mp3")

        # Load fonts
        self.font_small = pygame.font.SysFont('arial', 30)
        self.font_large = pygame.font.SysFont('arial', 50)

    def play_background_music(self):
        if self.sound_enabled:
            pygame.mixer.music.load('resources/bg_music_1.mp3')
            pygame.mixer.music.play(-1, 0)
        else:
            pygame.mixer.music.stop()

    def play_sound(self, sound):
        if self.sound_enabled:
            if sound == "crash": pygame.mixer.Sound.play(self.crash_sound)
            elif sound == 'ding': pygame.mixer.Sound.play(self.ding_sound)
    
    def reset(self):
        if hasattr(self, 'score') and self.score > self.high_score:
            self.high_score = self.score
        
        self.score = 0
        self.high_score = getattr(self, 'high_score', 0) # Keep high score between games
        self.speed = 10
        self.snake = Snake(self.snake_block_image, 1)
        self.apple = Apple(self.apple_image)
        self.play_background_music()

    def is_collision(self, x1, y1, x2, y2):
        return x1 == x2 and y1 == y2

    def draw_text(self, text, font, color, x, y):
        text_obj = font.render(text, True, color)
        text_rect = text_obj.get_rect(center=(x, y))
        self.surface.blit(text_obj, text_rect)
        return text_rect

    # --- MENU DRAWING METHODS ---
    def draw_main_menu(self):
        self.surface.blit(self.background_image, (0,0))
        self.draw_text('Snake Game', self.font_large, WHITE, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4)
        self.play_button = self.draw_text('Play', self.font_small, FONT_COLOR, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        self.settings_button = self.draw_text('Settings', self.font_small, FONT_COLOR, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 60)
        self.quit_button = self.draw_text('Quit', self.font_small, FONT_COLOR, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 120)

    def draw_settings_menu(self):
        self.surface.blit(self.background_image, (0,0))
        self.draw_text('Settings', self.font_large, WHITE, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4)
        sound_status = "ON" if self.sound_enabled else "OFF"
        theme_name = self.themes[self.current_theme_index]['name']
        self.sound_button = self.draw_text(f'Sound: {sound_status}', self.font_small, FONT_COLOR, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        self.theme_button = self.draw_text(f'Theme: {theme_name}', self.font_small, FONT_COLOR, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 60)
        self.back_button = self.draw_text('Back', self.font_small, FONT_COLOR, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 120)

    # --- GAMEPLAY DRAWING METHODS ---
    def render_game_elements(self):
        self.surface.blit(self.background_image, (0,0))
        self.snake.draw(self.surface)
        self.apple.draw(self.surface)
        score_text = self.font_small.render(f"Score: {self.score}", True, FONT_COLOR)
        high_score_text = self.font_small.render(f"High Score: {self.high_score}", True, FONT_COLOR)
        self.surface.blit(score_text, (SCREEN_WIDTH - 150, 10))
        self.surface.blit(high_score_text, (10, 10))

    def show_game_over(self):
        self.surface.blit(self.background_image, (0,0))
        self.draw_text(f"Game Over! Your score: {self.score}", self.font_large, WHITE, SCREEN_WIDTH/2, SCREEN_HEIGHT/3)
        self.draw_text("Press ENTER to return to the menu.", self.font_small, WHITE, SCREEN_WIDTH/2, SCREEN_HEIGHT/2)

    def play_logic(self):
        self.snake.walk()
        if self.is_collision(self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y):
            self.play_sound("ding")
            self.snake.increase_length()
            self.apple.move()
            self.score += 1
            self.speed += 0.5
        for i in range(1, self.snake.length):
            if self.is_collision(self.snake.x[0], self.snake.y[0], self.snake.x[i], self.snake.y[i]):
                raise Exception("Self collision")
        if not (0 <= self.snake.x[0] < SCREEN_WIDTH and 0 <= self.snake.y[0] < SCREEN_HEIGHT):
            raise Exception("Wall collision")

    def run(self):
        running = True
        while running:
            # --- EVENT HANDLING ---
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                
                # --- KEYBOARD EVENTS ---
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        running = False
                    if self.game_state == 'game_over' and event.key == K_RETURN:
                        self.game_state = 'main_menu'
                    if self.game_state == 'playing':
                        if event.key == K_UP: self.snake.set_direction('up')
                        if event.key == K_DOWN: self.snake.set_direction('down')
                        if event.key == K_LEFT: self.snake.set_direction('left')
                        if event.key == K_RIGHT: self.snake.set_direction('right')
                
                # --- MOUSE CLICK EVENTS ---
                if event.type == MOUSEBUTTONDOWN:
                    if self.game_state == 'main_menu':
                        if self.play_button.collidepoint(event.pos):
                            self.reset()
                            self.game_state = 'playing'
                        if self.settings_button.collidepoint(event.pos):
                            self.game_state = 'settings'
                        if self.quit_button.collidepoint(event.pos):
                            running = False
                    
                    elif self.game_state == 'settings':
                        if self.sound_button.collidepoint(event.pos):
                            self.sound_enabled = not self.sound_enabled
                            self.play_background_music() # Apply change immediately
                        if self.theme_button.collidepoint(event.pos):
                            self.current_theme_index = (self.current_theme_index + 1) % len(self.themes)
                            self.load_assets() # Reload assets for the new theme
                        if self.back_button.collidepoint(event.pos):
                            self.game_state = 'main_menu'

            # --- STATE-BASED LOGIC & DRAWING ---
            if self.game_state == 'main_menu':
                self.draw_main_menu()
            elif self.game_state == 'settings':
                self.draw_settings_menu()
            elif self.game_state == 'playing':
                try:
                    self.play_logic()
                    self.render_game_elements()
                except Exception:
                    self.play_sound("crash")
                    pygame.mixer.music.pause()
                    self.game_state = 'game_over'
            elif self.game_state == 'game_over':
                self.show_game_over()

            pygame.display.flip()
            self.clock.tick(self.speed if self.game_state == 'playing' else 30) # Use game speed when playing, else a fixed FPS

if __name__ == '__main__':
    game = Game()
    game.run()