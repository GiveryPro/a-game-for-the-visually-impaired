

import pygame
import numpy as np
import json
import os
import math
import random
from datetime import datetime
import sys


try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("pyttsx3 не установлен. Голосовое сопровождение отключено.")
    print("Установите: pip install pyttsx3")


pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)


SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60


COLORS = {
    'bg': (20, 20, 30),
    'player': (100, 200, 255),
    'collectible': (100, 255, 100),
    'enemy': (255, 80, 80),
    'ui_text': (255, 255, 255),
    'ui_panel': (40, 40, 55),
    'invincible': (255, 200, 100),
    'bonus': (255, 215, 0),
    'progress_bar': (0, 200, 0),
    'combo_text': (255, 150, 0),
}


HIGH_CONTRAST_COLORS = {
    'bg': (0, 0, 0),
    'player': (255, 255, 255),
    'collectible': (255, 255, 0),
    'enemy': (255, 255, 255),
    'ui_text': (255, 255, 0),
    'ui_panel': (0, 0, 0),
    'invincible': (255, 255, 0),
    'bonus': (255, 255, 255),
    'progress_bar': (255, 255, 255),
    'combo_text': (255, 255, 0),
}

class Logger:

    def __init__(self, filename="game_log.txt"):
        self.filename = filename
        self.log("=" * 50)
        self.log("ИГРА ЗАПУЩЕНА (версия 2.0)")
        self.log("=" * 50)

    def log(self, message):
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            with open(self.filename, 'a', encoding='utf-8') as f:
                f.write(f"[{timestamp}] {message}\n")
                f.flush()
        except Exception as e:
            print(f"Ошибка логирования: {e}")

class VoiceFeedback:

    def __init__(self):
        self.engine = None
        self.enabled = True
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', 150)
                self.engine.setProperty('volume', 0.8)
            except Exception as e:
                print(f"Ошибка инициализации TTS: {e}")
                self.engine = None

    def speak(self, message):
        if not self.enabled:
            return
        if self.engine:
            try:
                self.engine.say(message)
                self.engine.runAndWait()
            except Exception as e:
                print(f"[ГОЛОС] {message}")
        else:
            print(f"[ГОЛОС] {message}")

    def set_enabled(self, enabled):
        self.enabled = enabled
        if enabled and self.engine:
            self.speak("Голосовое сопровождение включено")

class Leaderboard:

    def __init__(self, filename="leaderboard.json"):
        self.filename = filename
        self.scores = []
        self.load()

    def load(self):

        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    self.scores = json.load(f)
            except:
                self.scores = []
        if not self.scores:
            self.scores = [("AAA", 0) for _ in range(10)]

    def save(self):

        try:
            with open(self.filename, 'w') as f:
                json.dump(self.scores[:10], f)
        except Exception as e:
            print(f"Ошибка сохранения рекордов: {e}")

    def add_score(self, name, score):

        self.scores.append((name.upper()[:3], score))
        self.scores.sort(key=lambda x: x[1], reverse=True)
        self.scores = self.scores[:10]
        self.save()


        for i, (n, s) in enumerate(self.scores):
            if n == name.upper()[:3] and s == score:
                return i + 1
        return None

    def get_highscore(self):

        return self.scores[0][1] if self.scores else 0

    def draw(self, screen, settings, title="ТАБЛИЦА РЕКОРДОВ"):

        if settings.blind_mode:
            return


        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))


        font_size = 48 if settings.large_ui else 36
        font = pygame.font.Font(None, font_size)
        title_text = font.render(title, True, (255, 215, 0))
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 80))


        item_font = pygame.font.Font(None, 32 if settings.large_ui else 24)
        y = 160
        for i, (name, score) in enumerate(self.scores[:10]):
            if score > 0:
                color = (255, 215, 0) if i == 0 else (255, 255, 255)
                text = f"{i+1:2d}. {name} - {score} очков"
                rendered = item_font.render(text, True, color)
                screen.blit(rendered, (SCREEN_WIDTH//2 - rendered.get_width()//2, y))
                y += 40


        hint_font = pygame.font.Font(None, 24)
        hint = hint_font.render("Нажмите любую клавишу для продолжения", True, (180, 180, 180))
        screen.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, SCREEN_HEIGHT - 100))

class Settings:

    def __init__(self, filename="settings.json"):
        self.filename = filename
        self.high_contrast = False
        self.no_effects = False
        self.large_ui = True
        self.spatial_audio = True
        self.vibration = True
        self.shape_coding = True
        self.adaptive_speed = True
        self.voice_feedback = True
        self.blind_mode = False

        self.profiles = {
            "normal": {
                "high_contrast": False, "no_effects": False, "large_ui": True,
                "spatial_audio": True, "vibration": True, "shape_coding": True,
                "adaptive_speed": True, "voice_feedback": True, "blind_mode": False
            },
            "glaucoma": {
                "high_contrast": True, "no_effects": False, "large_ui": False,
                "spatial_audio": True, "vibration": True, "shape_coding": False,
                "adaptive_speed": True, "voice_feedback": True, "blind_mode": False
            },
            "cataract": {
                "high_contrast": True, "no_effects": True, "large_ui": True,
                "spatial_audio": False, "vibration": True, "shape_coding": True,
                "adaptive_speed": False, "voice_feedback": True, "blind_mode": False
            },
            "achromatopsia": {
                "high_contrast": True, "no_effects": False, "large_ui": False,
                "spatial_audio": True, "vibration": True, "shape_coding": True,
                "adaptive_speed": True, "voice_feedback": True, "blind_mode": False
            }
        }
        self.load()

    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                    for key, value in data.items():
                        if hasattr(self, key):
                            setattr(self, key, value)
            except Exception as e:
                print(f"Ошибка загрузки настроек: {e}")

    def save(self):
        data = {k: v for k, v in self.__dict__.items()
                if not k.startswith('_') and k not in ['profiles', 'filename']}
        try:
            with open(self.filename, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")

    def toggle(self, setting_name):
        if hasattr(self, setting_name) and isinstance(getattr(self, setting_name), bool):
            setattr(self, setting_name, not getattr(self, setting_name))
            self.save()
            return True
        return False

    def load_profile(self, profile_name):
        if profile_name in self.profiles:
            profile = self.profiles[profile_name]
            for key, value in profile.items():
                if hasattr(self, key):
                    setattr(self, key, value)
            self.save()
            return True
        return False

    def get_color(self, color_key):
        if self.high_contrast:
            return HIGH_CONTRAST_COLORS.get(color_key, (255, 255, 255))
        return COLORS.get(color_key, (255, 255, 255))

class SoundGenerator:

    @staticmethod
    def generate_tone(frequency, duration, volume=0.3, pan=0.0):
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        t = np.linspace(0, duration, n_samples, False)
        wave = np.sin(2 * np.pi * frequency * t)
        envelope = np.linspace(1, 0, n_samples) ** 0.5
        wave = wave * envelope * volume
        wave_int = (wave * 32767).astype(np.int16)

        left_gain = (1 - pan) / 2 if pan < 0 else 0.5
        right_gain = (1 + pan) / 2 if pan > 0 else 0.5

        stereo_wave = np.zeros((n_samples, 2), dtype=np.int16)
        stereo_wave[:, 0] = (wave_int * left_gain).astype(np.int16)
        stereo_wave[:, 1] = (wave_int * right_gain).astype(np.int16)
        return pygame.sndarray.make_sound(stereo_wave)

    @staticmethod
    def pickup_sound():
        return SoundGenerator.generate_tone(880, 0.15, volume=0.4, pan=0.0)

    @staticmethod
    def hit_sound():
        sample_rate = 22050
        duration = 0.3
        n_samples = int(sample_rate * duration)
        t = np.linspace(0, duration, n_samples, False)
        freq = 150 * (1 - t) + 50 * t
        wave = np.sin(2 * np.pi * freq * t)
        envelope = np.linspace(1, 0, n_samples) ** 0.3
        wave = wave * envelope * 0.5
        wave_int = (wave * 32767).astype(np.int16)
        stereo_wave = np.zeros((n_samples, 2), dtype=np.int16)
        stereo_wave[:, 0] = wave_int
        stereo_wave[:, 1] = wave_int
        return pygame.sndarray.make_sound(stereo_wave)

    @staticmethod
    def enemy_spawn_sound(pan):
        return SoundGenerator.generate_tone(220, 0.2, volume=0.35, pan=pan)

    @staticmethod
    def level_up_sound():
        return SoundGenerator.generate_tone(440, 0.3, volume=0.5, pan=0.0)

    @staticmethod
    def bonus_sound():
        return SoundGenerator.generate_tone(660, 0.2, volume=0.45, pan=0.0)

    @staticmethod
    def combo_sound(base_freq):

        return SoundGenerator.generate_tone(base_freq, 0.1, volume=0.4, pan=0.0)

class Bonus:

    TYPES = ['points', 'life', 'shield', 'speed']

    def __init__(self, x, y, bonus_type=None):
        self.x = x
        self.y = y
        self.radius = 12
        self.type = bonus_type if bonus_type else random.choice(self.TYPES)
        self.lifetime = 300  # 5 секунд при 60 FPS
        self.age = 0

    def update(self):
        self.age += 1
        return self.age < self.lifetime

    def get_effect(self):
        if self.type == 'points':
            return {'points': 5}
        elif self.type == 'life':
            return {'life': 1}
        elif self.type == 'shield':
            return {'shield': 300}
        elif self.type == 'speed':
            return {'player_speed': 3}
        return {}

    def draw(self, screen, settings):
        if settings.blind_mode:
            return

        color = settings.get_color('bonus')

        if settings.shape_coding:

            points = []
            for i in range(5):
                angle = math.radians(i * 72 - 90)
                outer_x = self.x + math.cos(angle) * self.radius
                outer_y = self.y + math.sin(angle) * self.radius
                points.append((outer_x, outer_y))

                angle_inner = math.radians(i * 72 + 36 - 90)
                inner_x = self.x + math.cos(angle_inner) * (self.radius * 0.4)
                inner_y = self.y + math.sin(angle_inner) * (self.radius * 0.4)
                points.append((inner_x, inner_y))

            pygame.draw.polygon(screen, color, points)
        else:
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)

            font = pygame.font.Font(None, 16)
            symbol = {'points': '+5', 'life': '❤', 'shield': '🛡', 'speed': '⚡'}[self.type]
            text = font.render(symbol, True, (0, 0, 0))
            screen.blit(text, (self.x - 8, self.y - 8))

class Player:

    def __init__(self, x, y, radius=20):
        self.x = x
        self.y = y
        self.radius = radius
        self.base_speed = 5
        self.current_speed = 5
        self.speed_boost_timer = 0
        self.invincible_timer = 0
        self.invincible_duration = 60
        self.shield_timer = 0

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.current_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.current_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.current_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.current_speed

        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))

        if self.speed_boost_timer > 0:
            self.speed_boost_timer -= 1
            self.current_speed = self.base_speed + 3
        else:
            self.current_speed = self.base_speed

        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.shield_timer > 0:
            self.shield_timer -= 1

    def is_invincible(self):
        return self.invincible_timer > 0 or self.shield_timer > 0

    def activate_invincibility(self):
        self.invincible_timer = self.invincible_duration

    def activate_shield(self, duration):
        self.shield_timer = duration

    def activate_speed_boost(self, duration):
        self.speed_boost_timer = duration

    def draw(self, screen, settings):
        if settings.blind_mode:
            return

        color = settings.get_color('player')
        if self.shield_timer > 0:
            color = (100, 200, 255) if not settings.high_contrast else (255, 255, 255)
            # Эффект щита
            if not settings.no_effects:
                pygame.draw.circle(screen, (100, 150, 255),
                                 (int(self.x), int(self.y)), self.radius + 5, 3)
        elif self.is_invincible():
            color = settings.get_color('invincible')

        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
        eye_color = (0, 0, 0) if not settings.high_contrast else (255, 255, 0)
        pygame.draw.circle(screen, eye_color, (int(self.x - 7), int(self.y - 7)), 5)
        pygame.draw.circle(screen, eye_color, (int(self.x + 7), int(self.y - 7)), 5)

class Collectible:

    def __init__(self, x, y, radius=12):
        self.x = x
        self.y = y
        self.radius = radius

    def draw(self, screen, settings):
        if settings.blind_mode:
            return
        color = settings.get_color('collectible')
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                          self.radius * 2, self.radius * 2)

class Enemy:
    """Враг"""
    def __init__(self, x, y, size=24):
        self.x = x
        self.y = y
        self.size = size
        self.base_speed = 2.0
        self.speed = 2.0

    def update(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.hypot(dx, dy)
        if distance > 0:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed

    def set_speed(self, level, adaptive=False, base_multiplier=1.0):

        if adaptive:

            self.speed = min(1.5 + (level - 1) * 0.2, 3.5) * base_multiplier
        else:
            self.speed = 2.0

    def draw(self, screen, settings):
        if settings.blind_mode:
            return
        color = settings.get_color('enemy')
        rect = pygame.Rect(self.x - self.size//2, self.y - self.size//2, self.size, self.size)

        if settings.shape_coding:
            pygame.draw.rect(screen, color, rect)
            if not settings.high_contrast:
                eye_color = (255, 0, 0)
            else:
                eye_color = (255, 255, 255)
            pygame.draw.circle(screen, eye_color, (int(self.x - 5), int(self.y - 5)), 3)
            pygame.draw.circle(screen, eye_color, (int(self.x + 5), int(self.y - 5)), 3)
        else:
            pygame.draw.rect(screen, color, rect)

class SettingsMenu:

    def __init__(self, settings, voice_feedback):
        self.settings = settings
        self.voice_feedback = voice_feedback
        self.active = False
        self.font = None
        self.setup_font()

        self.setting_items = [
            ('high_contrast', 'Высокий контраст (глаукома/катаракта)'),
            ('no_effects', 'Отключить эффекты (эпилепсия/мигрень)'),
            ('large_ui', 'Крупный интерфейс (слабовидение)'),
            ('spatial_audio', 'Пространственный звук (слепота)'),
            ('vibration', 'Вибрация (глухослепота)'),
            ('shape_coding', 'Кодирование формой (дальтонизм)'),
            ('adaptive_speed', 'Адаптивная скорость врагов'),
            ('voice_feedback', 'Голосовое сопровождение'),
            ('blind_mode', 'Режим "только звук" (слепота)'),
        ]

    def setup_font(self):
        size = 32 if self.settings.large_ui else 24
        try:
            self.font = pygame.font.Font(None, size)
        except:
            self.font = pygame.font.SysFont('Arial', size)

    def toggle(self):
        self.active = not self.active
        if self.active and self.settings.voice_feedback:
            self.voice_feedback.speak("Меню настроек")

    def handle_event(self, event):
        if not self.active:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                self.toggle()
                return True

            key_map = {pygame.K_1: 'high_contrast', pygame.K_2: 'no_effects',
                      pygame.K_3: 'large_ui', pygame.K_4: 'spatial_audio',
                      pygame.K_5: 'vibration', pygame.K_6: 'shape_coding',
                      pygame.K_7: 'adaptive_speed', pygame.K_8: 'voice_feedback',
                      pygame.K_9: 'blind_mode'}
            if event.key in key_map:
                setting_name = key_map[event.key]
                self.settings.toggle(setting_name)
                if setting_name == 'large_ui':
                    self.setup_font()
                elif setting_name == 'voice_feedback':
                    self.voice_feedback.set_enabled(self.settings.voice_feedback)
                return True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_x, mouse_y = event.pos
            start_y = SCREEN_HEIGHT // 2 - 160
            for i, (key, desc) in enumerate(self.setting_items):
                item_y = start_y + i * 45
                if mouse_y >= item_y and mouse_y <= item_y + 40:
                    self.settings.toggle(key)
                    if key == 'large_ui':
                        self.setup_font()
                    elif key == 'voice_feedback':
                        self.voice_feedback.set_enabled(self.settings.voice_feedback)
                    return True
        return False

    def draw(self, screen):
        if not self.active or self.settings.blind_mode:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        title_font = pygame.font.Font(None, 48 if self.settings.large_ui else 36)
        title = title_font.render("НАСТРОЙКИ ДОСТУПНОСТИ", True, (255, 255, 255))
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 50))

        start_y = SCREEN_HEIGHT // 2 - 160
        for i, (key, desc) in enumerate(self.setting_items):
            value = getattr(self.settings, key)
            color = (100, 255, 100) if value else (255, 100, 100)
            status = "ВКЛ" if value else "ВЫКЛ"

            rect_y = start_y + i * 45
            pygame.draw.rect(screen, (60, 60, 80), (150, rect_y, SCREEN_WIDTH - 300, 38))
            pygame.draw.rect(screen, (100, 100, 120), (150, rect_y, SCREEN_WIDTH - 300, 38), 2)

            text = self.font.render(desc, True, (255, 255, 255))
            screen.blit(text, (170, rect_y + 8))
            status_text = self.font.render(status, True, color)
            screen.blit(status_text, (SCREEN_WIDTH - 180, rect_y + 8))

class Game:

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Доступная игра 2.0 - Собирай, избегай, повышай уровень!")
        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False
        self.show_leaderboard = False
        self.waiting_for_name = False
        self.player_name = ""

        self.logger = Logger()
        self.settings = Settings()
        self.voice_feedback = VoiceFeedback()
        self.voice_feedback.set_enabled(self.settings.voice_feedback)
        self.settings_menu = SettingsMenu(self.settings, self.voice_feedback)
        self.leaderboard = Leaderboard()

        self.player = None
        self.collectibles = []
        self.enemies = []
        self.bonuses = []

        self.score = 0
        self.lives = 3
        self.level = 1
        self.combo = 0
        self.combo_timer = 0
        self.last_pickup_time = 0

        self.spawn_timer_collect = 0
        self.spawn_timer_enemy = 0
        self.spawn_timer_bonus = 0
        self.max_objects = 10

        self.pickup_sound = SoundGenerator.pickup_sound()
        self.hit_sound = SoundGenerator.hit_sound()
        self.level_up_sound = SoundGenerator.level_up_sound()
        self.bonus_sound = SoundGenerator.bonus_sound()

        self.has_joystick = False
        self.joystick = None
        pygame.joystick.init()
        if pygame.joystick.get_count() > 0:
            self.has_joystick = True
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()

        self.glaucoma_emulation = False
        self.flash_timer = 0

        self.reset_game()
        self.logger.log("Игра запущена успешно")
        if self.settings.voice_feedback:
            self.voice_feedback.speak("Game started. Level 1")

    def get_level(self):

        return min((self.score // 10) + 1, 10)

    def get_progress_to_next_level(self):

        return self.score % 10

    def update_level(self):

        new_level = self.get_level()
        if new_level > self.level:
            self.level = new_level
            self.logger.log(f"Достигнут уровень {self.level}")


            self.flash_timer = 10


            self.level_up_sound.play()


            if self.settings.voice_feedback:
                self.voice_feedback.speak(f"Level {self.level}")


            if self.settings.vibration:
                self.trigger_vibration()

    def apply_bonus(self, bonus):

        effect = bonus.get_effect()

        if 'points' in effect:
            self.score += effect['points']
            self.logger.log(f"Бонус: +{effect['points']} очков")
            if self.settings.voice_feedback:
                self.voice_feedback.speak(f"Bonus points. Total {self.score}")

        if 'life' in effect and self.lives < 5:
            self.lives = min(self.lives + effect['life'], 5)
            self.logger.log(f"Бонус: +{effect['life']} жизнь. Жизней: {self.lives}")
            if self.settings.voice_feedback:
                self.voice_feedback.speak("Extra life")

        if 'shield' in effect:
            self.player.activate_shield(effect['shield'])
            self.logger.log("Бонус: активирован щит на 5 секунд")
            if self.settings.voice_feedback:
                self.voice_feedback.speak("Shield active")

        if 'player_speed' in effect:
            self.player.activate_speed_boost(effect['player_speed'] * 60)
            self.logger.log("Бонус: временное ускорение")
            if self.settings.voice_feedback:
                self.voice_feedback.speak("Speed boost")

        self.bonus_sound.play()

    def reset_game(self):
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.collectibles.clear()
        self.enemies.clear()
        self.bonuses.clear()
        self.score = 0
        self.lives = 3
        self.level = 1
        self.combo = 0
        self.combo_timer = 0

        self.spawn_timer_collect = 0
        self.spawn_timer_enemy = 0
        self.spawn_timer_bonus = 0

        for _ in range(3):
            self.spawn_collectible()

    def game_over(self):

        self.logger.log(f"ИГРА ОКОНЧЕНА. Финальный счёт: {self.score}")
        if self.settings.voice_feedback:
            self.voice_feedback.speak(f"Game over. Final score: {self.score}")


        if self.score > self.leaderboard.get_highscore() or len([s for s in self.leaderboard.scores if s[1] > 0]) < 10:
            self.waiting_for_name = True
            self.player_name = ""
            if self.settings.voice_feedback:
                self.voice_feedback.speak("New high score! Enter your name using keyboard")
        else:
            self.show_leaderboard = True

    def handle_name_input(self, event):

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and self.player_name:
                position = self.leaderboard.add_score(self.player_name, self.score)
                if position and self.settings.voice_feedback:
                    self.voice_feedback.speak(f"Rank {position} on leaderboard")
                self.waiting_for_name = False
                self.show_leaderboard = True
            elif event.key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif len(self.player_name) < 3 and event.unicode.isalnum():
                self.player_name += event.unicode.upper()

    def draw_name_input(self):

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        font = pygame.font.Font(None, 48)
        text1 = font.render("НОВЫЙ РЕКОРД!", True, (255, 215, 0))
        text2 = font.render(f"Введите имя (3 буквы): {self.player_name}_", True, (255, 255, 255))

        self.screen.blit(text1, (SCREEN_WIDTH//2 - text1.get_width()//2, SCREEN_HEIGHT//2 - 100))
        self.screen.blit(text2, (SCREEN_WIDTH//2 - text2.get_width()//2, SCREEN_HEIGHT//2))

        pygame.display.flip()

    def spawn_collectible(self):
        if len(self.collectibles) < self.max_objects:
            x = random.randint(30, SCREEN_WIDTH - 30)
            y = random.randint(30, SCREEN_HEIGHT - 30)
            self.collectibles.append(Collectible(x, y))

    def spawn_enemy(self):
        if len(self.enemies) < self.max_objects:
            side = random.randint(0, 3)
            if side == 0:
                x = 10
                y = random.randint(30, SCREEN_HEIGHT - 30)
                pan = -1.0
            elif side == 1:
                x = SCREEN_WIDTH - 10
                y = random.randint(30, SCREEN_HEIGHT - 30)
                pan = 1.0
            else:
                x = random.randint(30, SCREEN_WIDTH - 30)
                y = 10 if side == 2 else SCREEN_HEIGHT - 10
                pan = 0.0

            enemy = Enemy(x, y)

            level_multiplier = 0.8 + (self.level - 1) * 0.1
            enemy.set_speed(self.level, self.settings.adaptive_speed, level_multiplier)
            self.enemies.append(enemy)

            if self.settings.spatial_audio:
                SoundGenerator.enemy_spawn_sound(pan).play()

    def spawn_bonus(self):
        if len(self.bonuses) < 3:
            x = random.randint(30, SCREEN_WIDTH - 30)
            y = random.randint(30, SCREEN_HEIGHT - 30)
            self.bonuses.append(Bonus(x, y))

    def handle_collisions(self):
        current_time = pygame.time.get_ticks()


        for collectible in self.collectibles[:]:
            if math.hypot(self.player.x - collectible.x, self.player.y - collectible.y) < self.player.radius + collectible.radius:
                self.collectibles.remove(collectible)


                if current_time - self.last_pickup_time < 1000:  # 1 секунда
                    self.combo = min(self.combo + 1, 5)

                    combo_freq = 440 + (self.combo * 50)
                    SoundGenerator.combo_sound(combo_freq).play()

                    if self.combo >= 2 and self.settings.vibration:
                        self.trigger_vibration()

                    if self.settings.voice_feedback and self.combo == 5:
                        self.voice_feedback.speak("Max combo!")
                else:
                    self.combo = 1

                self.last_pickup_time = current_time


                points_gained = 1 + self.combo
                self.score += points_gained

                self.pickup_sound.play()
                self.logger.log(f"Собран предмет. Комбо: {self.combo}, +{points_gained} очков. Счёт: {self.score}")


                self.update_level()


        for bonus in self.bonuses[:]:
            if math.hypot(self.player.x - bonus.x, self.player.y - bonus.y) < self.player.radius + bonus.radius:
                self.bonuses.remove(bonus)
                self.apply_bonus(bonus)
                self.update_level()


        for enemy in self.enemies[:]:
            if math.hypot(self.player.x - enemy.x, self.player.y - enemy.y) < self.player.radius + enemy.size/2:
                if not self.player.is_invincible():
                    self.enemies.remove(enemy)
                    self.lives -= 1
                    self.combo = 0
                    self.hit_sound.play()
                    self.logger.log(f"Потеря жизни. Осталось: {self.lives}")

                    if self.settings.voice_feedback:
                        self.voice_feedback.speak(f"Life lost. {self.lives} lives remaining")

                    if self.settings.vibration:
                        self.trigger_vibration()

                    self.player.activate_invincibility()

                    if self.lives <= 0:
                        self.game_over()
                        return

    def trigger_vibration(self):
        if self.has_joystick and self.joystick:
            try:
                self.joystick.rumble(0.5, 0.5, 200)
            except:
                self.emulate_mouse_vibration()
        else:
            self.emulate_mouse_vibration()

    def emulate_mouse_vibration(self):
        current_pos = pygame.mouse.get_pos()
        for _ in range(3):
            pygame.mouse.set_pos(current_pos[0] + 3, current_pos[1])
            pygame.time.wait(10)
            pygame.mouse.set_pos(current_pos[0] - 3, current_pos[1])
            pygame.time.wait(10)
        pygame.mouse.set_pos(current_pos[0], current_pos[1])

    def draw_progress_bar(self):

        if self.settings.blind_mode:
            return

        progress = self.get_progress_to_next_level()
        bar_width = 400
        bar_height = 20
        bar_x = SCREEN_WIDTH // 2 - bar_width // 2
        bar_y = SCREEN_HEIGHT - 40


        pygame.draw.rect(self.screen, (60, 60, 80), (bar_x, bar_y, bar_width, bar_height))

        fill_width = (progress / 10) * bar_width
        color = self.settings.get_color('progress_bar')
        pygame.draw.rect(self.screen, color, (bar_x, bar_y, fill_width, bar_height))


        pygame.draw.rect(self.screen, (150, 150, 150), (bar_x, bar_y, bar_width, bar_height), 2)


        font = pygame.font.Font(None, 20)
        text = font.render(f"Уровень {self.level}  ({progress}/10 до след. уровня)", True, (200, 200, 200))
        self.screen.blit(text, (bar_x + bar_width//2 - text.get_width()//2, bar_y - 20))

    def draw_combo(self):

        if self.settings.blind_mode or self.combo < 2:
            return

        font_size = 36 if self.combo >= 3 else 28
        font = pygame.font.Font(None, font_size)
        color = (255, 100 + (self.combo * 30), 0)
        text = font.render(f"x{self.combo} COMBO!", True, color)


        alpha = 200 + int(55 * math.sin(pygame.time.get_ticks() * 0.01))
        text.set_alpha(alpha)

        self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 120))

    def draw_flash_effect(self):

        if self.flash_timer > 0:
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash.set_alpha(100)
            flash.fill((255, 255, 255))
            self.screen.blit(flash, (0, 0))
            self.flash_timer -= 1

    def draw_glaucoma_mask(self):
        if not self.glaucoma_emulation or self.settings.blind_mode:
            return

        mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        mask.fill((0, 0, 0))
        center_x, center_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        visible_radius = 150
        pygame.draw.circle(mask, (0, 0, 0, 0), (center_x, center_y), visible_radius)
        mask.set_alpha(200)
        self.screen.blit(mask, (0, 0))

    def update(self):
        if self.paused or self.waiting_for_name or self.show_leaderboard:
            return

        keys = pygame.key.get_pressed()
        self.player.update(keys)


        level_multiplier = 0.8 + (self.level - 1) * 0.1
        for enemy in self.enemies:
            if self.settings.adaptive_speed:
                enemy.set_speed(self.level, True, level_multiplier)
            enemy.update(self.player)


        for bonus in self.bonuses[:]:
            if not bonus.update():
                self.bonuses.remove(bonus)


        spawn_delay = max(60, 120 - (self.level - 1) * 5)
        self.spawn_timer_collect += 1
        if self.spawn_timer_collect >= spawn_delay:
            self.spawn_timer_collect = 0
            self.spawn_collectible()


        enemy_spawn_delay = max(90, 180 - (self.level - 1) * 8)
        self.spawn_timer_enemy += 1
        if self.spawn_timer_enemy >= enemy_spawn_delay:
            self.spawn_timer_enemy = 0
            self.spawn_enemy()


        self.spawn_timer_bonus += 1
        if self.spawn_timer_bonus >= 900:
            self.spawn_timer_bonus = 0
            self.spawn_bonus()

        self.handle_collisions()

    def draw_ui(self):
        if self.settings.blind_mode:
            return

        panel_height = 80 if self.settings.large_ui else 60
        font_size = 36 if self.settings.large_ui else 24

        panel_rect = pygame.Rect(0, 0, SCREEN_WIDTH, panel_height)
        pygame.draw.rect(self.screen, self.settings.get_color('ui_panel'), panel_rect)

        font = pygame.font.Font(None, font_size)


        score_text = font.render(f"Счёт: {self.score}", True, self.settings.get_color('ui_text'))
        self.screen.blit(score_text, (20, panel_height//2 - score_text.get_height()//2))

        level_text = font.render(f"Ур.{self.level}", True, self.settings.get_color('ui_text'))
        self.screen.blit(level_text, (200, panel_height//2 - level_text.get_height()//2))


        lives_text = font.render(f"Жизни: {self.lives}", True, self.settings.get_color('ui_text'))
        self.screen.blit(lives_text, (SCREEN_WIDTH - 150, panel_height//2 - lives_text.get_height()//2))


        hint_font = pygame.font.Font(None, 20)
        hints = "Стрелки/WASD | M:настройки | P:пауза | R:сброс | TAB:рекорды | L:уровень(озвучка)"
        hint_render = hint_font.render(hints, True, (180, 180, 180))
        self.screen.blit(hint_render, (20, panel_height - 22))


        if self.glaucoma_emulation:
            gl_font = pygame.font.Font(None, 24)
            gl_text = gl_font.render("ТУННЕЛЬНОЕ ЗРЕНИЕ (эмуляция)", True, (255, 100, 100))
            self.screen.blit(gl_text, (SCREEN_WIDTH//2 - gl_text.get_width()//2, panel_height + 5))

        self.draw_progress_bar()
        self.draw_combo()

    def draw(self):
        if self.settings.blind_mode:
            self.screen.fill((0, 0, 0))
        else:
            self.screen.fill(self.settings.get_color('bg'))
            for collectible in self.collectibles:
                collectible.draw(self.screen, self.settings)
            for enemy in self.enemies:
                enemy.draw(self.screen, self.settings)
            for bonus in self.bonuses:
                bonus.draw(self.screen, self.settings)
            self.player.draw(self.screen, self.settings)

        self.draw_ui()
        self.draw_glaucoma_mask()
        self.draw_flash_effect()
        self.settings_menu.draw(self.screen)

        if self.show_leaderboard:
            self.leaderboard.draw(self.screen, self.settings)
        elif self.waiting_for_name:
            self.draw_name_input()

        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.logger.log("Игра закрыта")
                self.running = False

            if self.waiting_for_name:
                self.handle_name_input(event)
                return

            if self.show_leaderboard:
                if event.type == pygame.KEYDOWN:
                    self.show_leaderboard = False
                    self.reset_game()
                return

            if self.settings_menu.handle_event(event):
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    self.settings_menu.toggle()
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                    if self.settings.voice_feedback:
                        self.voice_feedback.speak("Пауза" if self.paused else "Продолжить")
                elif event.key == pygame.K_r:
                    self.reset_game()
                elif event.key == pygame.K_TAB:
                    self.show_leaderboard = True
                elif event.key == pygame.K_l and self.settings.blind_mode:

                    progress = self.get_progress_to_next_level()
                    self.voice_feedback.speak(f"Level {self.level}. {progress} points to next level")
                elif event.key == pygame.K_g:
                    self.glaucoma_emulation = not self.glaucoma_emulation
                elif event.key == pygame.K_b:
                    self.settings.toggle('blind_mode')
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                    profile_map = {pygame.K_1: "normal", pygame.K_2: "glaucoma",
                                  pygame.K_3: "cataract", pygame.K_4: "achromatopsia"}
                    self.settings.load_profile(profile_map[event.key])
                    self.settings_menu.setup_font()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()