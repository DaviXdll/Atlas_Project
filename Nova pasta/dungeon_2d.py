import pygame
import random
import sys
import time
from typing import List, Optional, Tuple

# Inicializa Pygame
pygame.init()

# Configurações
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 32
GRID_WIDTH = SCREEN_WIDTH // TILE_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // TILE_SIZE

# Cores
COLORS = {
    'background': (15, 20, 40),
    'wall': (50, 60, 80),
    'floor': (25, 30, 50),
    'player': (0, 255, 0),
    'enemy': (255, 80, 80)
}

class Particle:
    def __init__(self, x: int, y: int, color: Tuple[int, int, int]):
        self.x = x
        self.y = y
        self.color = color
        self.life = 1.0
    
    def update(self):
        self.life -= 0.02
        return self.life > 0
    
    def draw(self, surface: pygame.Surface):
        alpha = int(255 * self.life)
        size = int(TILE_SIZE // 4 * self.life)
        rect = pygame.Rect(self.x - size//2, self.y - size//2, size, size)
        pygame.draw.circle(surface, (*self.color[:3], alpha), (self.x, self.y), size)

class Tile:
    def __init__(self):
        self.type = 'floor'
        self.blocked = False
    
    def draw(self, surface: pygame.Surface, x: int, y: int, color: Tuple[int, int, int]):
        pygame.draw.rect(surface, color, (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))

class Entity:
    def __init__(self, x: int, y: int, name: str = None):
        self.x = x
        self.y = y
        self.name = name or f"Enemy {x},{y}"
        self.active = True
    
    def move(self, dx: int, dy: int) -> bool:
        new_x = self.x + dx
        new_y = self.y + dy
        
        if 0 <= new_x < GRID_WIDTH and 0 <= new_y < GRID_HEIGHT:
            tile = dungeon.map[new_y][new_x]
            if not tile.blocked:
                self.x = new_x
                self.y = new_y
                return True
        return False
    
    def draw(self, surface: pygame.Surface):
        if not self.active:
            return
        
        color = COLORS['enemy']
        radius = TILE_SIZE // 2 - 4
        
        for i in range(radius + 1):
            shade = int(255 * (i / radius) * 0.3)
            pygame.draw.circle(surface, (*color[:3], shade), 
                              (self.x * TILE_SIZE + TILE_SIZE // 2, self.y * TILE_SIZE + TILE_SIZE // 2),
                              radius - i)
        
        eye_offset = 6
        pygame.draw.circle(surface, (255, 255, 200), 
                          (self.x * TILE_SIZE + TILE_SIZE // 2 - eye_offset, self.y * TILE_SIZE + TILE_SIZE // 2 - 4), 3)
        pygame.draw.circle(surface, (255, 255, 200), 
                          (self.x * TILE_SIZE + TILE_SIZE // 2 + eye_offset, self.y * TILE_SIZE + TILE_SIZE // 2 - 4), 3)

class Player(Entity):
    def __init__(self, x: int = GRID_WIDTH // 2, y: int = GRID_HEIGHT // 2):
        super().__init__(x, y)
        self.hp = 100
        self.max_hp = 100
        self.attack = 15
        self.defense = 8
        self.gold = 0
        self.level = 1
        self.xp = 0
        self.xp_to_level = 100
    
    def take_damage(self, damage: int):
        actual_damage = max(1, damage - self.defense)
        self.hp -= actual_damage
        
        if self.hp <= 0:
            self.active = False

class Dungeon:
    def __init__(self):
        self.width = GRID_WIDTH
        self.height = GRID_HEIGHT
        self.map: List[List[Tile]] = []
        self.player: Optional[Player] = None
        self.enemies: List[Entity] = []
        self.items: List[Tuple[int, int, str]] = []
        self.level = 1
        self.floor = 0
        self.particles: List[Particle] = []

    def generate_level(self):
        dungeon.map = [[Tile() for _ in range(dungeon.width)] 
                       for _ in range(dungeon.height)]
        
        for y in range(dungeon.height):
            for x in range(dungeon.width):
                if random.random() < 0.15:
                    dungeon.map[y][x].type = 'wall'
                    dungeon.map[y][x].blocked = True
        
        spawn_x, spawn_y = GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2 - 3
        dungeon.player = Player(spawn_x, spawn_y)

    def spawn_enemies(self):
        num_enemies = random.randint(5 + self.level * 2, 10 + self.level * 3)
        
        enemy_types = [
            ('Slime', (60, 5), 15, 8),
            ('Goblin', (45, 12), 20, 10),
            ('Orc', (35, 18), 25, 14),
            ('Troll', (25, 22), 30, 16),
        ]
        
        for _ in range(num_enemies):
            x = random.randint(2, self.width - 4)
            y = random.randint(2, self.height - 4)
            
            if dungeon.map[y][x].type == 'floor' and \
               abs(x - dungeon.player.x) > 3 or abs(y - dungeon.player.y) > 3:
                
                enemy_type = random.choice(enemy_types)
                name, base_hp, attack, xp_val = enemy_type[:4]
                
                hp_mult = 1 + (self.level - 1) * 0.3
                enemy = Entity(x, y)
                enemy.hp = int(base_hp * hp_mult)
                enemy.max_hp = enemy.hp
                enemy.attack = attack
                
                dungeon.enemies.append(enemy)

    def spawn_items(self):
        num_items = random.randint(3 + self.level, 6 + self.level)
        
        item_types = [('potion', 'Potion'), ('sword', 'Sword'), 
                      ('shield', 'Shield'), ('gold', 'Gold')]
        
        for _ in range(num_items):
            x = random.randint(2, self.width - 4)
            y = random.randint(2, self.height - 4)
            
            if dungeon.map[y][x].type == 'floor':
                item_type, name = random.choice(item_types)
                dungeon.items.append((x, y, item_type))

    def spawn_particles(self, x: int, y: int, color: Tuple[int, int, int]):
        for _ in range(random.randint(5, 10)):
            self.particles.append(Particle(x * TILE_SIZE + TILE_SIZE // 2, 
                                          y * TILE_SIZE + TILE_SIZE // 2, color))

    def take_turn(self):
        if random.random() < 0.1 + (self.level * 0.02):
            enemy = random.choice(self.enemies)
            damage = max(1, enemy.attack - self.player.defense // 2)
            
            dungeon.player.take_damage(damage)
            
            if dungeon.player.active:
                print(f"\n⚔️ {enemy.name} ataca! Você sofreu {damage} de dano!")
                for _ in range(5):
                    self.particles.append(Particle(self.player.x * TILE_SIZE + TILE_SIZE // 2,
                                                  self.player.y * TILE_SIZE + TILE_SIZE // 2, COLORS['enemy']))

    def check_enemies(self):
        for enemy in dungeon.enemies:
            dx = self.player.x - enemy.x
            dy = self.player.y - enemy.y
            
            if abs(dx) <= 1 and abs(dy) <= 1:
                damage = max(1, self.player.attack - random.randint(0, 3))
                enemy.hp -= damage
                
                print(f"\n⚔️ Você ataca {enemy.name} causando {damage} de dano!")
                
                if enemy.hp <= 0:
                    dungeon.enemies.remove(enemy)
                    self.player.xp += enemy.max_hp // 2
                    self.player.gold += random.randint(3, 8) * (1 + self.level // 2)
                    
                    print(f"✅ {enemy.name} derrotado! Ganhou XP e Ouro!")

    def check_items(self):
        for i, (x, y, item_type) in enumerate(dungeon.items):
            if self.player.x == x and self.player.y == y:
                dungeon.items.pop(i)
                
                if item_type == 'potion':
                    heal_amount = random.randint(20, 40) + self.level * 5
                    dungeon.player.hp = min(dungeon.player.hp + heal_amount, dungeon.player.max_hp)
                    print(f"\n🍷 Bebida de Cura! Recuperou {heal_amount} HP!")
                
                elif item_type == 'sword':
                    attack_boost = random.randint(3, 6) + self.level * 2
                    dungeon.player.attack += attack_boost
                    print(f"⚔️ Espada encontrada! ATK aumentado em {attack_boost}!")
                
                elif item_type == 'shield':
                    defense_boost = random.randint(2, 4) + self.level * 1.5
                    dungeon.player.defense += defense_boost
                    print(f"🛡️ Escudo encontrado! DEF aumentado em {defense_boost:.0f}!")

    def level_up(self):
        if self.player.xp >= self.player.xp_to_level:
            self.player.level += 1
            self.player.xp -= self.player.xp_to_level
            self.player.max_hp += 20
            self.player.hp = self.player.max_hp
            self.player.attack += 3
            self.player.defense += 2
            self.player.xp_to_level = int(self.player.xp_to_level * 1.4)
            
            print(f"\n🎉 NÍVEL {self.player.level}! HP: {self.player.hp}/{self.player.max_hp}")

    def draw(self, surface: pygame.Surface):
        surface.fill(COLORS['background'])
        
        for y in range(self.height):
            for x in range(self.width):
                tile = self.map[y][x]
                color = COLORS['wall'] if tile.type == 'wall' else COLORS['floor']
                tile.draw(surface, x, y, color)
        
        for enemy in dungeon.enemies:
            enemy.draw(surface)
        
        player_x = self.player.x * TILE_SIZE + TILE_SIZE // 2
        player_y = self.player.y * TILE_SIZE + TILE_SIZE // 2
        
        for i in range(3):
            glow_size = TILE_SIZE // 2 - 6 - (i * 4)
            shade = 100 - (i * 30)
            pygame.draw.circle(surface, (*COLORS['player'][:3], shade), 
                              (player_x, player_y), glow_size)
        
        pygame.draw.circle(surface, COLORS['player'], 
                          (player_x, player_y), TILE_SIZE // 2 - 4)
        
        eye_offset = 6
        pygame.draw.circle(surface, (255, 255, 200), 
                          (player_x - eye_offset, player_y - 4), 3)
        pygame.draw.circle(surface, (255, 255, 200), 
                          (player_x + eye_offset, player_y - 4), 3)

    def draw_particles(self, surface: pygame.Surface):
        particles_to_remove = []
        for particle in self.particles:
            if not particle.update():
                particles_to_remove.append(particle)
        
        for particle in particles_to_remove:
            self.particles.remove(particle)
        
        for particle in self.particles:
            particle.draw(surface)

def draw_ui(surface: pygame.Surface, player: Player, dungeon: Dungeon):
    ui_rect = pygame.Rect(0, 0, SCREEN_WIDTH, 50)
    pygame.draw.rect(surface, (20, 25, 40), ui_rect)
    
    font = pygame.font.Font(None, 24)
    
    stats = [
        f"HP: {player.hp}/{player.max_hp}",
        f"Atk: {player.attack} | Def: {player.defense}",
        f"Nível: {player.level} | XP: {player.xp}/{player.xp_to_level}",
        f"Dourado: {player.gold}"
    ]
    
    y_offset = 10
    for stat in stats:
        text = font.render(stat, True, (255, 255, 255))
        surface.blit(text, (20, y_offset))
        y_offset += 25

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Dungeon Crawler 2D")
    
    clock = pygame.time.Clock()
    dungeon = Dungeon()
    player = Player()
    dungeon.player = player
    
    font = pygame.font.Font(None, 36)
    
    intro = """
    ╔═══════════════════════════════════════════╗
    ║       🏰 WELCOME TO THE DUNGEON! 🏰      ║
    ║                                           ║
    ║  Explore the depths, defeat monsters,     ║
    ║  collect loot and become a legend!        ║
    ╚═══════════════════════════════════════════╝
    
    CONTROLS:
      WASD / Setas - Mover
      Espaço - Atacar
      R - Recompensar inimigos
      Q - Sair
    
    Pressione ESPAÇO para começar!"""
    
    text = font.render(intro, True, (255, 255, 255))
    rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
    screen.blit(text, rect)
    pygame.display.flip()
    
    start_time = time.time()
    while time.time() - start_time < 3:
        clock.tick(60)
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                print(f"\n💀 Você alcançou o nível {player.level}!")
                print(f"Ouro total coletado: {player.gold}")
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                keys = pygame.key.get_pressed()
                
                if event.key == pygame.K_ESCAPE or (keys[pygame.K_q] and not dungeon.player.active):
                    print(f"\n💀 Você alcançou o nível {player.level}!")
                    print(f"Ouro total coletado: {player.gold}")
                    sys.exit()
                
                if event.key in [pygame.K_w, pygame.K_UP] and dungeon.player.active:
                    dungeon.player.move(0, -1)
                
                elif event.key in [pygame.K_s, pygame.K_DOWN] and dungeon.player.active:
                    dungeon.player.move(0, 1)
                
                elif event.key in [pygame.K_a, pygame.K_LEFT] and dungeon.player.active:
                    dungeon.player.move(-1, 0)
                    
                elif event.key in [pygame.K_d, pygame.K_RIGHT] and dungeon.player.active:
                    dungeon.player.move(1, 0)
                
                elif event.key == pygame.K_SPACE and dungeon.player.active:
                    damage = max(1, player.attack - random.randint(0, 3))
                    
                    closest_enemy = None
                    min_dist = float('inf')
                    
                    for enemy in dungeon.enemies:
                        dist = ((enemy.x - player.x)**2 + (enemy.y - player.y)**2)**0.5
                        if dist < 1.5 and dist < min_dist:
                            min_dist = dist
                            closest_enemy = enemy
                    
                    if closest_enemy:
                        closest_enemy.hp -= damage
                        
                        print(f"\n⚔️ ATACA! {closest_enemy.name} recebeu {damage} de dano!")
                        
                        if closest_enemy.hp <= 0:
                            dungeon.enemies.remove(closest_enemy)
                            player.xp += closest_enemy.max_hp // 2
                            player.gold += random.randint(3, 8) * (1 + dungeon.level // 2)
                            
                            print(f"✅ {closest_enemy.name} derrotado!")
                        
                        if abs(player.x - closest_enemy.x) <= 1 and abs(player.y - closest_enemy.y) <= 1:
                            damage_back = max(1, closest_enemy.attack - random.randint(0, 2))
                            player.take_damage(damage_back)
                            
                elif event.key == pygame.K_r and dungeon.player.active:
                    for enemy in list(dungeon.enemies):
                        if random.random() < 0.3 + dungeon.level * 0.1:
                            damage = max(1, player.attack // 2)
                            enemy.hp -= damage
                            
                            if enemy.hp <= 0:
                                dungeon.enemies.remove(enemy)
                                player.xp += enemy.max_hp // 4
                                print(f"💰 Inimigo recompensado e derrotado!")

        if dungeon.player.active and dungeon.floor == 0:
            dungeon.generate_level()
            dungeon.spawn_enemies()
            dungeon.spawn_items()

            dungeon.check_enemies()
            dungeon.check_items()

            if not dungeon.player.active:
                print(f"\n💀 Você morreu no nível {dungeon.level}!")
                print(f"Ouro coletado: {player.gold}")
                sys.exit()

        dungeon.level_up()

        screen.fill(COLORS['background'])
        dungeon.draw(screen)
        draw_ui(screen, player, dungeon)
