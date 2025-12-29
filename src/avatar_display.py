import pygame
import math
import random

class Particle:
    def __init__(self, center):
        self.pos = list(center)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(0.5, 1.5)
        self.vel = [math.cos(angle) * speed, math.sin(angle) * speed]
        self.alpha = 255
        self.color = random.choice([(0, 242, 255), (112, 0, 255), (255, 255, 255)])
        self.size = random.randint(1, 2)
        self.lifetime = 120 # 2 seconds at 60fps

    def update(self):
        self.pos[0] += self.vel[0]
        self.pos[1] += self.vel[1]
        self.alpha = max(0, self.alpha - 2.1)
        self.lifetime -= 1
        if random.random() < 0.1:
            self.alpha = max(0, self.alpha - 50)
        return self.lifetime > 0

    def draw(self, surface):
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, int(self.alpha)), (self.size, self.size), self.size)
        surface.blit(s, (self.pos[0] - self.size, self.pos[1] - self.size), special_flags=pygame.BLEND_ADD)

class MiraiOrb:
    def __init__(self):
        self.core_color = (0, 242, 255)
        self.particles = []
        self.glow_surfaces = {}

    def _get_glow_surface(self, size, color, alpha):
        key = (size, color, alpha)
        if key not in self.glow_surfaces:
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            center = size // 2
            for r in range(center, 0, -1):
                a = int(alpha * (1 - (r / center))**2)
                pygame.draw.circle(surf, (*color, a), (center, center), r)
            self.glow_surfaces[key] = surf
        return self.glow_surfaces[key]

    def draw(self, surface, is_speaking, queue_size=0):
        width, height = surface.get_size()
        center = (width // 2, height // 2)
        ticks = pygame.time.get_ticks()
        
        emit_count = 4 if is_speaking else 1
        for _ in range(emit_count):
            if random.random() < 0.3:
                self.particles.append(Particle(center))
        
        self.particles = [p for p in self.particles if p.update()]
        for p in self.particles:
            p.draw(surface)

        pulse_speed = 0.005 if is_speaking else 0.002
        base_pulse = math.sin(ticks * pulse_speed) * 0.05 + 1.0
        
        layers = [
            {"size": 450, "color": (0, 100, 255), "alpha": 40, "speed": 0.001},
            {"size": 300, "color": (112, 0, 255), "alpha": 80, "speed": 0.0015},
            {"size": 180, "color": (0, 242, 255), "alpha": 150, "speed": 0.002}
        ]

        for i, layer in enumerate(layers):
            p = math.sin(ticks * layer["speed"] + i) * 0.1 + base_pulse
            s_size = int(layer["size"] * p)
            if s_size <= 0: continue
            glow = self._get_glow_surface(s_size, layer["color"], layer["alpha"])
            surface.blit(glow, (center[0] - s_size // 2, center[1] - s_size // 2), special_flags=pygame.BLEND_ADD)

        core_r = int(50 * base_pulse)
        if is_speaking: core_r += random.randint(-2, 2)
        pygame.draw.circle(surface, self.core_color, center, core_r)
        pygame.draw.circle(surface, (220, 255, 255), center, int(core_r * 0.7))

class HUD:
    def __init__(self):
        font_name = "Consolas" if "consolas" in pygame.font.get_fonts() else "Courier"
        self.font = pygame.font.SysFont(font_name, 18)
        self.bold_font = pygame.font.SysFont(font_name, 20, bold=True)
        self.history = [] 
        self.max_history = 100 # Increased for scrolling
        self.scroll_offset = 0
        
        self.current_mirai_text = ""
        self.revealed_text = ""
        self.char_idx = 0
        self.last_type_tick = 0
        
    def add_to_history(self, sender, text):
        self.history.append((sender, text))
        if len(self.history) > self.max_history:
            self.history.pop(0)
        # Auto-scroll to bottom on new message
        self.scroll_offset = 0

    def update_mirai_text(self, text):
        if text != self.current_mirai_text:
            if self.current_mirai_text and self.revealed_text:
                self.add_to_history("MIRAI", self.revealed_text)
            self.current_mirai_text = text
            self.revealed_text = ""
            self.char_idx = 0
            self.scroll_offset = 0

    def scroll(self, direction):
        # direction: 1 for up, -1 for down
        self.scroll_offset = max(0, min(self.scroll_offset + direction, len(self.history) - 5))

    def draw(self, surface, current_typing):
        width, height = surface.get_size()
        ticks = pygame.time.get_ticks()
        
        if self.char_idx < len(self.current_mirai_text):
            if ticks - self.last_type_tick > 30:
                self.char_idx += 1
                self.revealed_text = self.current_mirai_text[:self.char_idx]
                self.last_type_tick = ticks

        box_h = height * 0.35 # Slightly larger for more history
        overlay = pygame.Surface((width - 40, box_h), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (10, 10, 20, 180), (0, 0, width - 40, box_h), border_radius=10)
        pygame.draw.rect(overlay, (0, 242, 255, 120), (0, 0, width - 40, box_h), width=1, border_radius=10)
        surface.blit(overlay, (20, height - box_h - 20))

        # Visible area for history
        visible_lines = 6
        history_to_show = self.history
        if self.scroll_offset > 0:
            end_idx = len(self.history) - self.scroll_offset
            start_idx = max(0, end_idx - visible_lines)
            history_to_show = self.history[start_idx:end_idx]
        else:
            history_to_show = self.history[-visible_lines:] if len(self.history) > visible_lines else self.history

        draw_y = height - box_h + 10
        for i, (sender, text) in enumerate(history_to_show):
            color = (0, 242, 255) if sender == "MIRAI" else (200, 200, 200)
            label_surf = self.bold_font.render(f"{sender}: ", True, color)
            surface.blit(label_surf, (40, draw_y))
            
            # Simple truncation for display
            display_text = text if len(text) < 75 else text[:72] + "..."
            txt_surf = self.font.render(display_text, True, (255, 255, 255))
            surface.blit(txt_surf, (110, draw_y))
            draw_y += 22

        # Draw a small scroll indicator if not at bottom
        if self.scroll_offset > 0:
            scroll_msg = self.font.render(f"SCROLL: {self.scroll_offset}", True, (255, 255, 0))
            surface.blit(scroll_msg, (width - 150, height - box_h + 10))

        # 4. Current Mirai Speech
        if self.revealed_text:
            label = self.bold_font.render("MIRAI: ", True, (0, 242, 255))
            surface.blit(label, (40, height - 85))
            
            words = self.revealed_text.split()
            line = ""
            line_count = 0
            for word in words:
                test_line = line + word + " "
                if self.font.size(test_line)[0] < width - 150:
                    line = test_line
                else:
                    txt = self.font.render(line, True, (255, 255, 255))
                    surface.blit(txt, (110, height - 85 + line_count * 20))
                    line = word + " "
                    line_count += 1
            txt = self.font.render(line, True, (255, 255, 255))
            surface.blit(txt, (110, height - 85 + line_count * 20))

        # 5. Active Typing Line
        typing_label = self.bold_font.render("YOU: ", True, (255, 255, 255))
        surface.blit(typing_label, (40, height - 45))
        typing_txt = self.font.render(current_typing + "_", True, (0, 242, 255))
        surface.blit(typing_txt, (110, height - 45))

def draw_vignette(surface):
    width, height = surface.get_size()
    vignette = pygame.Surface((width, height), pygame.SRCALPHA)
    for i in range(0, 150, 2):
        alpha = int(200 * (i / 150)**2)
        pygame.draw.rect(vignette, (0, 0, 0, alpha), (0, 0, width, height), width=i*2)
    surface.blit(vignette, (0, 0))
