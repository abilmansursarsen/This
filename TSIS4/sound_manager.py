import os
import pygame

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

class SoundManager:
    def __init__(self, settings):
        self.settings = settings
        self.enabled = bool(settings.get("sound", False))
        self.ready = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.ready = True
            self.sounds = {
                "eat": pygame.mixer.Sound(os.path.join(ASSETS_DIR, "eat.wav")),
                "poison": pygame.mixer.Sound(os.path.join(ASSETS_DIR, "poison.wav")),
                "powerup": pygame.mixer.Sound(os.path.join(ASSETS_DIR, "powerup.wav")),
                "crash": pygame.mixer.Sound(os.path.join(ASSETS_DIR, "crash.wav")),
                "shield": pygame.mixer.Sound(os.path.join(ASSETS_DIR, "shield.wav")),
                "click": pygame.mixer.Sound(os.path.join(ASSETS_DIR, "click.wav")),
            }
            for sound in self.sounds.values():
                sound.set_volume(0.45)
            pygame.mixer.music.load(os.path.join(ASSETS_DIR, "background.wav"))
            pygame.mixer.music.set_volume(0.25)
        except Exception as e:
            print("Sound init error:", e)
            self.ready = False

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        self.settings["sound"] = self.enabled
        if not self.enabled:
            self.stop_music()
        else:
            self.play_music()

    def play_music(self):
        if self.ready and self.enabled and not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)

    def stop_music(self):
        if self.ready:
            pygame.mixer.music.stop()

    def play(self, name):
        if self.ready and self.enabled and name in self.sounds:
            self.sounds[name].play()
