import random
import time
from enum import Enum
from typing import List, Tuple, Optional

class Direction(Enum):
    UP = 'UP'
    DOWN = 'DOWN'
    LEFT = 'LEFT'
    RIGHT = 'RIGHT'

DIRECTIONS = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]

class Entity:
    def __init__(self, x: int, y: int, name: str, char: str, color: str):
        self.x = x
        self.y = y
        self.name = name
        self.char = char
        self.color = color
    
    def move(self, direction: Direction) -> Optional['Entity']:
        if direction == Direction.UP and self.y > 0:
            return Entity(self.x, self.y - 1, self.name, self.char, self.color)
        elif direction == Direction.DOWN and self.y < 24:
            return Entity(self.x, self.y + 1, self.name, self.char, self.color)
        elif direction == Direction.LEFT and self.x > 0:
            return Entity(self.x - 1, self.y, self.name, self.char, self.color)
        elif direction == Direction.RIGHT and self.x < 79:
            return Entity(self.x + 1, self.y, self.name, self.char, self.color)
        return None

class Player(Entity):
    def __init__(self, x: int = 38, y: int = 12):
        super().__init__(x, y, "Hero", "@", "green")
        self.hp = 50
        self.max_hp = 50
        self.armor = 5
        self.attack = 10
        self.gold = 0
        self.level = 1
        self.xp = 0
        self.xp_to_level = 50

    def take_damage(self, damage: int) -> None:
        damage -= self.armor
        if damage > 0:
            self.hp -= damage
    
    def heal(self, amount: int) -> None:
        self.hp = min(self.hp + amount, self.max_hp)

class Monster(Entity):
    def __init__(self, x: int, y: int, name: str, char: str, color: str, 
                 hp: int = 20, attack: int = 5, xp: int = 10, gold: int = 5):
        super().__init__(x, y, name, char, color)
        self.hp = hp
        self.max_hp = hp
        self.attack = attack
        self.xp = xp
        self.gold = gold

class Item(Entity):
    def __init__(self, x: int, y: int, name: str, char: str, color: str, 
                 effect: Optional[str] = None, amount: int = 1):
        super().__init__(x, y, name, char, color)
        self.effect = effect
        self.amount = amount

class Dungeon:
    def __init__(self, width: int = 80, height: int = 25):
        self.width = width
        self.height = height
        self.player: Optional[Player] = None
        self.enemies: List[Monster] = []
        self.items: List[Item] = []
        self.level = 1
        self.floor = 0

    def spawn_monster(self, x: int, y: int) -> Monster:
        monster_names = ["Slime", "Goblin", "Orc", "Troll", "Skeleton", "Bat", "Wolf"]
        colors = {"Slime": "cyan", "Goblin": "yellow", "Orc": "magenta", 
                  "Troll": "red", "Skeleton": "white", "Bat": "gray", "Wolf": "brown"}
        
        name = random.choice(monster_names)
        monster = Monster(x, y, name, colors[name], colors[name])
        
        if self.level == 1:
            monster.hp = random.randint(15, 25)
            monster.attack = random.randint(3, 8)
            monster.xp = random.randint(8, 15)
            monster.gold = random.randint(4, 10)
        elif self.level == 2:
            monster.hp = random.randint(25, 40)
            monster.attack = random.randint(6, 12)
            monster.xp = random.randint(15, 25)
            monster.gold = random.randint(8, 15)
        else:
            monster.hp = random.randint(35, 55)
            monster.attack = random.randint(10, 20)
            monster.xp = random.randint(25, 40)
            monster.gold = random.randint(12, 25)
        
        return monster

    def spawn_item(self, x: int, y: int) -> Item:
        item_names = ["Potion", "Sword", "Shield"]
        colors = {"Potion": "green", "Sword": "cyan", "Shield": "magenta"}
        
        name = random.choice(item_names)
        item = Item(x, y, name, colors[name], colors[name])
        
        if name == "Potion":
            item.effect = "heal"
            item.amount = random.randint(10, 25)
        elif name == "Sword":
            item.effect = "attack"
            item.amount = random.randint(3, 8)
        else:
            item.effect = "armor"
            item.amount = random.randint(2, 6)
        
        return item

    def generate_floor(self) -> None:
        self.enemies.clear()
        self.items.clear()
        num_monsters = random.randint(5 + self.level * 3, 10 + self.level * 4)
        
        for _ in range(num_monsters):
            x = random.randint(2, self.width - 6)
            y = random.randint(2, self.height - 4)
            if (x, y) not in [(e.x, e.y) for e in self.enemies] and \
               (x, y) not in [(i.x, i.y) for i in self.items]:
                self.enemies.append(self.spawn_monster(x, y))

    def generate_items(self) -> None:
        num_items = random.randint(2 + self.level, 5 + self.level)
        
        for _ in range(num_items):
            x = random.randint(2, self.width - 6)
            y = random.randint(2, self.height - 4)
            if (x, y) not in [(e.x, e.y) for e in self.enemies] and \
               (x, y) not in [(i.x, i.y) for i in self.items]:
                self.items.append(self.spawn_item(x, y))

    def take_turn(self) -> None:
        if random.random() < 0.15 + (self.level * 0.02):
            monster = random.choice(self.enemies)
            damage = max(1, monster.attack - random.randint(0, self.player.armor // 2))
            self.player.take_damage(damage)
            print(f"\n⚔️ {monster.name} ataca você causando {damage} de dano!")

    def level_up(self) -> None:
        if self.player.xp >= self.player.xp_to_level:
            self.player.level += 1
            self.player.xp -= self.player.xp_to_level
            self.player.max_hp += 10
            self.player.hp = self.player.max_hp
            self.player.armor += 2
            self.player.attack += 3
            self.player.xp_to_level = int(self.player.xp_to_level * 1.5)
            print(f"\n🎉 NÍVEL {self.player.level}! HP: {self.player.hp}/{self.player.max_hp}, ATK: {self.player.attack}, ARMOR: {self.player.armor}")

def draw_map(dungeon: Dungeon, player: Player) -> None:
    map = [[' ' for _ in range(dungeon.width)] for _ in range(dungeon.height)]
    
    # Spawn point
    map[12][38] = '.'
    
    # Monsters
    for enemy in dungeon.enemies:
        if random.random() < 0.7:
            map[enemy.y][enemy.x] = enemy.char
    
    # Items
    for item in dungeon.items:
        if random.random() < 0.5:
            map[item.y][item.x] = item.char
    
    # Player
    map[player.y][player.x] = '@'
    
    print("\n" + "=" * dungeon.width)
    print(f"Nível {dungeon.level} | HP: {player.hp}/{player.max_hp} | XP: {player.xp}/{player.xp_to_level}")
    print(f"Atk: {player.attack} | Armor: {player.armor} | Ouro: {player.gold}")
    print("=" * dungeon.width)
    
    for y in range(dungeon.height):
        line = ""
        for x in range(dungeon.width):
            c = map[y][x]
            if c == ' ':
                continue
            color_map = {'@': 'green', '.': 'cyan', '#': 'yellow', '@': 'magenta'}
            print(f"\033[{color_map.get(c, 'white')}m{c}\033[0m", end="")
        print()
    print("=" * dungeon.width)

def show_loot(player: Player) -> None:
    if player.items:
        print("\n🎒 Inventário:")
        for item in player.items:
            effect = f" (HP+{item.amount})" if item.effect == "heal" else \
                     f" (ATK+{item.amount})" if item.effect == "attack" else \
                     f" (ARMOR+{item.amount})"
            print(f"  - {item.name}: {effect}")

def show_enemies(dungeon: Dungeon) -> None:
    if dungeon.enemies:
        print("\n👾 Inimigos:")
        for enemy in dungeon.enemies:
            hp_bar = "█" * (enemy.hp // 2) + "-" * ((10 - enemy.hp // 2))
            print(f"  {enemy.name}: [{hp_bar}] HP: {enemy.hp}/{enemy.max_hp}")

def main() -> None:
    dungeon = Dungeon()
    player = Player()
    dungeon.player = player
    
    intro = """
    ╔═══════════════════════════════════════════════╗
    ║         🏰 WELCOME TO THE DUNGEON! 🏰         ║
    ║                                                ║
    ║  Explore the depths, defeat monsters,          ║
    ║  collect loot and become a legend!             ║
    ║                                                ║
    ╚═══════════════════════════════════════════════╝
    
    CONTROLS:
      U - Move Up    D - Move Down
      L - Move Left  R - Move Right
      S - Search     Q - Quit
    
    Press 'S' to search for monsters and items!"""
    print(intro)
    
    while True:
        draw_map(dungeon, player)
        
        move = input("\n> ").strip().upper()
        
        if move == 'Q':
            print(f"\n💀 Game Over! You reached floor {dungeon.floor}")
            print(f"Final Level: {player.level} | Total Gold: {player.gold}")
            break
        
        if move in ['U', 'D', 'L', 'R']:
            direction = Direction[move]
            new_pos = player.move(direction)
            
            if new_pos:
                # Check for enemy collision
                enemies_at_new_pos = [e for e in dungeon.enemies 
                                     if (new_pos.x, new_pos.y) == (e.x, e.y)]
                
                if enemies_at_new_pos:
                    damage = max(1, player.attack - random.randint(0, 3))
                    enemy = enemies_at_new_pos[0]
                    enemy.hp -= damage
                    
                    print(f"\n⚔️ Você ataca {enemy.name} causando {damage} de dano!")
                    
                    if enemy.hp <= 0:
                        index = dungeon.enemies.index(enemy)
                        dungeon.enemies.pop(index)
                        player.xp += enemy.xp
                        player.gold += enemy.gold
                        print(f"✅ {enemy.name} derrotado! Ganhou {enemy.xp} XP e {enemy.gold} ouro")
                    
                    else:
                        damage_back = max(1, enemy.attack - random.randint(0, 2))
                        player.take_damage(damage_back)
                        print(f"\n🛡️ {enemy.name} contra-ataca causando {damage_back} de dano!")
                
                # Check for item pickup
                items_at_new_pos = [i for i in dungeon.items 
                                   if (new_pos.x, new_pos.y) == (i.x, i.y)]
                
                if items_at_new_pos:
                    item = items_at_new_pos[0]
                    index = dungeon.items.index(item)
                    dungeon.items.pop(index)
                    
                    print(f"\n🎁 Encontrado: {item.name}!")
                    
                    if item.effect == "heal":
                        player.heal(item.amount)
                        print(f"   Cura {item.amount} HP")
                    elif item.effect == "attack":
                        player.attack += item.amount
                        print(f"   Aumenta ATK em {item.amount}")
                    else:
                        player.armor += item.amount
                        print(f"   Aumenta Armor em {item.amount}")
                
                # Check for level up
                if player.xp >= player.xp_to_level:
                    player.level_up()
        
        elif move == 'S':
            dungeon.take_turn()
            
            # Chance to spawn new items/monsters on higher levels
            if random.random() < 0.1 and dungeon.floor > 1:
                for _ in range(random.randint(1, 2)):
                    x = random.randint(2, dungeon.width - 6)
                    y = random.randint(2, dungeon.height - 4)
                    if (x, y) not in [(e.x, e.y) for e in dungeon.enemies] and \
                       (x, y) not in [(i.x, i.y) for i in dungeon.items]:
                        dungeon.items.append(dungeon.spawn_item(x, y))
            
            show_loot(player)
            show_enemies(dungeon)

if __name__ == "__main__":
    main()
