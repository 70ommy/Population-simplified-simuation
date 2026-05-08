import pygame
import numpy as np
import random
import pickle
from dataclasses import dataclass, field
from typing import List, Tuple, Optional
from enum import Enum
from main import Individual


class DietType(Enum):
    """Diet type for individuals."""
    HERBIVORE = 0
    OMNIVORE = 1
    CARNIVORE = 2


@dataclass
class Position:
    """2D position in the world."""
    x: float
    y: float


@dataclass
class Terrain:
    """Represents a terrain cell with environmental properties."""
    height: float  # 0-1, affects movement difficulty
    temperature: float  # -1 to 1, affects survival
    food_richness: float  # 0-1, probability of finding food
    current_food: float = 1.0  # 0-1, depletes when harvested
    is_explored: bool = False
    
    def regenerate(self, rate: float = 0.01):
        """Regenerate food over time."""
        self.current_food = min(1.0, self.current_food + rate)
    
    def deplete(self, amount: float = 0.3):
        """Deplete food when harvested."""
        self.current_food = max(0.0, self.current_food - amount)


class Landscape:
    """2D landscape with varying terrain characteristics."""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.grid = [[Terrain(0, 0, 0) for _ in range(width)] for _ in range(height)]
        self._generate_landscape()
    
    def _generate_landscape(self):
        """Generate a varied landscape using Perlin-like noise."""
        # Generate height map
        for y in range(self.height):
            for x in range(self.width):
                # Simple multi-octave noise simulation
                height = (
                    self._noise(x * 0.05, y * 0.05) * 0.5 +
                    self._noise(x * 0.1, y * 0.1) * 0.3 +
                    self._noise(x * 0.2, y * 0.2) * 0.2
                )
                
                # Temperature varies with height and latitude
                temp_base = 1.0 - (y / self.height) * 2  # Colder at top
                temperature = temp_base - height * 0.5  # Colder at high altitude
                temperature = max(-1, min(1, temperature))
                
                # Food richness: moderate in temperate zones, low in extremes
                food_richness = 1.0 - abs(temperature) * 0.7
                food_richness *= (1.0 - height * 0.3)  # Less food at high altitude
                food_richness = max(0, min(1, food_richness))
                
                self.grid[y][x] = Terrain(height, temperature, food_richness)
    
    def _noise(self, x: float, y: float) -> float:
        """Simple pseudo-random noise function."""
        n = int(x * 12.9898 + y * 78.233)
        return (np.sin(n) * 43758.5453) % 1.0
    
    def get_terrain(self, x: int, y: int) -> Terrain:
        """Get terrain at position, with bounds checking."""
        x = max(0, min(self.width - 1, int(x)))
        y = max(0, min(self.height - 1, int(y)))
        return self.grid[y][x]
    
    def regenerate_all(self, rate: float = 0.01):
        """Regenerate food in all terrain cells."""
        for row in self.grid:
            for terrain in row:
                terrain.regenerate(rate)


@dataclass
class VisualIndividual:
    """Individual with visual representation and spatial behavior."""
    individual: Individual
    position: Position
    target_position: Optional[Position] = field(default=None)
    color: Tuple[int, int, int] = field(default_factory=lambda: (255, 255, 255))
    temperature_adaptation: float = 0.0  # -1 to 1, tolerance to temperature
    exploration_timer: int = 0
    diet_type: DietType = DietType.OMNIVORE
    size: float = 1.0  # 0.5-2.0, affects visibility and food needs
    intelligence: float = 0.5  # 0-1, affects pathfinding
    camouflage: float = 0.0  # 0-1, affects predator detection
    defense: float = 0.5  # 0-1, ability to defend against attacks
    herd_bonus: float = 0.0  # Temporary defense bonus from nearby herbivores
    kills: int = 0
    successful_defenses: int = 0
    
    def __post_init__(self):
        if self.target_position is None:
            self.target_position = Position(self.position.x, self.position.y)
        
        # Color based on diet and traits
        if self.diet_type == DietType.CARNIVORE:
            base_r, base_g, base_b = 200, 50, 50  # Red for carnivores
        elif self.diet_type == DietType.HERBIVORE:
            base_r, base_g, base_b = 50, 200, 50  # Green for herbivores
        else:
            base_r, base_g, base_b = 150, 150, 50  # Yellow for omnivores
        
        violence = max(0, min(1, self.individual.violence))
        kindness = max(0, min(1, self.individual.kindness))
        
        self.color = (
            int(base_r * (0.5 + violence * 0.5)),
            int(base_g * (0.5 + kindness * 0.5)),
            int(base_b * (0.5 + self.intelligence * 0.5))
        )
    
    @property
    def is_alive(self) -> bool:
        """Check if individual is alive."""
        return self.individual.is_alive()
    
    def is_predator(self) -> bool:
        """Check if individual is a predator."""
        return self.diet_type == DietType.CARNIVORE
    
    def is_prey(self) -> bool:
        """Check if individual is prey."""
        return self.diet_type == DietType.HERBIVORE
    
    def can_hunt(self, prey: 'VisualIndividual') -> bool:
        """Check if can hunt this prey."""
        if not self.is_predator():
            return False
        if not prey.is_prey() and prey.diet_type != DietType.OMNIVORE:
            return False
        return self.individual.strength > prey.individual.strength * 0.7
    
    def hunt(self, prey: 'VisualIndividual', nearby_herbivores: Optional[List['VisualIndividual']] = None) -> bool:
        """Hunt and kill prey with defense mechanics."""
        if not self.can_hunt(prey):
            return False
        
        if nearby_herbivores is None:
            nearby_herbivores = []
        
        # Calculate hunter strength
        hunter_score = self.individual.strength + self.individual.speed
        
        # Calculate prey defense
        prey_score = prey.individual.speed + prey.camouflage * 0.5
        prey_score += prey.defense * 0.8  # Defense trait
        prey_score += prey.herd_bonus  # Herd protection
        
        # Herd defense: nearby herbivores help defend
        herd_defense = len(nearby_herbivores) * 0.3
        prey_score += herd_defense
        
        # Size matters: larger prey harder to take down
        if prey.size > self.size:
            prey_score += (prey.size - self.size) * 0.5
        
        # Attempt hunt
        if hunter_score > prey_score:
            # Successful hunt
            prey.individual.hunger = 0
            self.individual.eat_food()
            self.individual.eat_food()
            self.kills += 1
            return True
        else:
            # Failed hunt - prey defended successfully
            prey.successful_defenses += 1
            # Predator gets marked as dangerous and slowed
            self.individual.failed_attack_penalty = min(0.5, self.individual.failed_attack_penalty + 0.15)
            self.individual.is_dangerous = True
            return False
    
    def calculate_herd_bonus(self, all_individuals: List['VisualIndividual']):
        """Calculate defense bonus from nearby herbivores."""
        if not self.is_prey():
            self.herd_bonus = 0.0
            return
        
        # Count nearby herbivores within 40 units
        nearby_herbivores = sum(1 for ind in all_individuals
                               if ind != self and ind.is_alive
                               and ind.is_prey()
                               and abs(ind.position.x - self.position.x) < 40
                               and abs(ind.position.y - self.position.y) < 40)
        
        # Each nearby herbivore adds 0.2 to defense (max 1.0)
        self.herd_bonus = min(1.0, nearby_herbivores * 0.2)
    
    def decide_movement(self, landscape: Landscape, all_individuals: List['VisualIndividual']):
        """Decide where to move based on intelligence, diet, and environment."""
        if self.exploration_timer > 0:
            self.exploration_timer -= 1
            return
        
        current_terrain = landscape.get_terrain(int(self.position.x), int(self.position.y))
        
        # Intelligence affects search radius and decision quality
        search_radius = 20 + int((self.individual.curiosity + self.intelligence) * 30)
        samples = 10 + int(self.intelligence * 10)
        best_score = -float('inf')
        best_pos = None
        
        for _ in range(samples):
            dx = random.randint(-search_radius, search_radius)
            dy = random.randint(-search_radius, search_radius)
            new_x = max(0, min(landscape.width - 1, int(self.position.x + dx)))
            new_y = max(0, min(landscape.height - 1, int(self.position.y + dy)))
            
            terrain = landscape.get_terrain(new_x, new_y)
            
            # Score based on diet type
            score = 0
            
            if self.is_predator():
                # Predators look for prey
                nearby_prey = [ind for ind in all_individuals
                             if ind.is_alive and self.can_hunt(ind)
                             and abs(ind.position.x - new_x) < 30
                             and abs(ind.position.y - new_y) < 30]
                score += len(nearby_prey) * 50
            else:
                # Herbivores and omnivores look for food, avoid predators
                score += terrain.food_richness * terrain.current_food * 100
                
                nearby_predators = [ind for ind in all_individuals
                                  if ind.is_alive and ind.is_predator()
                                  and abs(ind.position.x - new_x) < 40
                                  and abs(ind.position.y - new_y) < 40]
                score -= len(nearby_predators) * 80
            
            # Temperature risk
            temp_diff = abs(terrain.temperature - self.temperature_adaptation)
            if temp_diff > 0.5:
                score -= 50 * temp_diff
                if self.individual.curiosity > 0.7:
                    score += 30  # Curious individuals take risks
            
            # Prefer unexplored areas if curious
            if not terrain.is_explored and self.individual.curiosity > 0.5:
                score += 20
            
            # Avoid crowded areas
            nearby_count = sum(1 for ind in all_individuals 
                             if ind.is_alive and 
                             abs(ind.position.x - new_x) < 10 and 
                             abs(ind.position.y - new_y) < 10)
            score -= nearby_count * 10
            
            if score > best_score:
                best_score = score
                best_pos = Position(new_x, new_y)
        
        if best_pos:
            self.target_position = best_pos
            self.exploration_timer = 20
    
    def move_towards_target(self, landscape: Landscape):
        """Move towards target position."""
        if not self.is_alive or self.target_position is None:
            return
        
        dx = self.target_position.x - self.position.x
        dy = self.target_position.y - self.position.y
        distance = (dx**2 + dy**2)**0.5
        
        if distance > 1:
            # Speed affects movement (with penalty for failed attacks)
            effective_speed = self.individual.get_effective_speed()
            move_speed = 1 + effective_speed * 2
            self.position.x += (dx / distance) * move_speed
            self.position.y += (dy / distance) * move_speed
        
        # Mark terrain as explored
        terrain = landscape.get_terrain(int(self.position.x), int(self.position.y))
        terrain.is_explored = True
    
    def check_survival(self, landscape: Landscape) -> bool:
        """Check if individual survives in current environment."""
        if not self.is_alive:
            return False
        
        terrain = landscape.get_terrain(int(self.position.x), int(self.position.y))
        temp_diff = abs(terrain.temperature - self.temperature_adaptation)
        
        # Death from extreme temperature without adaptation
        if temp_diff > 0.7:
            death_chance = (temp_diff - 0.7) * 0.3
            if random.random() < death_chance:
                # Kill the individual by setting hunger to 0
                self.individual.hunger = 0
                return False
        
        return True
    
    def try_collect_food(self, landscape: Landscape, season_multiplier: float = 1.0) -> bool:
        """Try to collect food at current position with resource depletion."""
        if self.is_predator():
            return False  # Carnivores hunt, don't gather
        
        terrain = landscape.get_terrain(int(self.position.x), int(self.position.y))
        
        # Food collection based on terrain richness, current food, and size
        collection_chance = terrain.food_richness * terrain.current_food * 0.1 * season_multiplier
        collection_chance *= (2.0 - self.size)  # Smaller individuals find food easier
        
        if random.random() < collection_chance:
            self.individual.eat_food()
            terrain.deplete(0.2 + self.size * 0.1)  # Deplete based on size
            
            if random.random() < 0.3:
                self.individual.store_food()
            return True
        return False


class VisualSimulation:
    """Graphical simulation with pygame."""
    
    def __init__(self, width: int = 1000, height: int = 700, population_size: int = 40):
        pygame.init()
        self.screen_width = width
        self.screen_height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Enhanced Evolution Simulation")
        self.clock = pygame.time.Clock()
        
        # Create landscape (reserve space for UI)
        self.landscape = Landscape(width, height - 100)
        
        # Create population with varied diets
        self.population: List[VisualIndividual] = []
        for _ in range(population_size):
            individual = Individual.random()
            pos = Position(
                random.randint(width // 4, 3 * width // 4),
                random.randint((height - 100) // 4, 3 * (height - 100) // 4)
            )
            
            # Assign diet based on violence
            if individual.violence > 0.7:
                diet = DietType.CARNIVORE
            elif individual.violence < 0.3:
                diet = DietType.HERBIVORE
            else:
                diet = DietType.OMNIVORE
            
            vis_ind = VisualIndividual(
                individual, pos,
                temperature_adaptation=random.uniform(-0.5, 0.5),
                diet_type=diet,
                size=random.uniform(0.7, 1.5),
                intelligence=random.uniform(0.3, 0.8),
                camouflage=random.uniform(0, 0.5),
                defense=random.uniform(0.3, 0.7)
            )
            self.population.append(vis_ind)
        
        self.generation = 0
        self.paused = False
        self.show_terrain = True
        self.selected_individual: Optional[VisualIndividual] = None
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 24)
        
        # Season tracking
        self.season = 0
        self.season_counter = 0
        self.season_length = 600
        
        # Camera controls
        self.camera_x = 0
        self.camera_y = 0
        self.zoom = 1.0
        self.follow_individual: Optional[VisualIndividual] = None
    
    def get_season_name(self) -> str:
        """Get current season name."""
        seasons = ["Spring", "Summer", "Fall", "Winter"]
        return seasons[self.season]
    
    def get_season_multiplier(self) -> float:
        """Get food multiplier for current season."""
        multipliers = [1.2, 1.5, 1.0, 0.5]
        return multipliers[self.season]
    
    def get_season_color(self) -> Tuple[int, int, int]:
        """Get color tint for current season."""
        if self.season == 0:  # Spring
            return (100, 255, 100)
        elif self.season == 1:  # Summer
            return (255, 255, 100)
        elif self.season == 2:  # Fall
            return (255, 150, 50)
        else:  # Winter
            return (200, 200, 255)
    
    def handle_click(self, pos: Tuple[int, int]):
        """Handle mouse click for selecting individuals."""
        x, y = pos
        world_x = x / self.zoom + self.camera_x
        world_y = y / self.zoom + self.camera_y
        
        # Find closest individual
        closest = None
        min_dist = 20
        
        for ind in self.population:
            if ind.is_alive:
                dist = ((ind.position.x - world_x)**2 + (ind.position.y - world_y)**2)**0.5
                if dist < min_dist:
                    min_dist = dist
                    closest = ind
        
        self.selected_individual = closest
        if closest:
            self.follow_individual = closest
    
    def draw_landscape(self):
        """Draw the terrain."""
        for y in range(0, self.screen_height, 4):
            for x in range(0, self.screen_width, 4):
                terrain = self.landscape.get_terrain(x, y)
                
                if self.show_terrain:
                    # Color based on temperature and height
                    temp_color = int((terrain.temperature + 1) * 127.5)
                    height_color = int(terrain.height * 100)
                    
                    # Blue for cold, red for hot, green for moderate
                    if terrain.temperature < -0.3:
                        r = max(0, min(255, height_color))
                        g = max(0, min(255, height_color))
                        b = max(0, min(255, 150 + temp_color // 2))
                        color = (r, g, b)
                    elif terrain.temperature > 0.3:
                        r = max(0, min(255, 150 + temp_color // 2))
                        g = max(0, min(255, height_color))
                        b = max(0, min(255, height_color))
                        color = (r, g, b)
                    else:
                        r = max(0, min(255, height_color))
                        g = max(0, min(255, 100 + int(terrain.food_richness * 100)))
                        b = max(0, min(255, height_color))
                        color = (r, g, b)
                    
                    pygame.draw.rect(self.screen, color, (x, y, 4, 4))
    
    def draw_individuals(self):
        """Draw all individuals."""
        for ind in self.population:
            if ind.is_alive:
                screen_x = int((ind.position.x - self.camera_x) * self.zoom)
                screen_y = int((ind.position.y - self.camera_y) * self.zoom)
                
                # Skip if off-screen
                if screen_x < -50 or screen_x > self.screen_width + 50:
                    continue
                if screen_y < -50 or screen_y > self.screen_height - 100 + 50:
                    continue
                
                radius = int((3 + ind.individual.strength * 3) * ind.size * self.zoom)
                
                # Highlight selected
                if ind == self.selected_individual:
                    pygame.draw.circle(self.screen, (255, 255, 0),
                                     (screen_x, screen_y), radius + 4, 3)
                
                # Mark dangerous
                if ind.individual.is_dangerous:
                    pygame.draw.circle(self.screen, (255, 0, 0),
                                     (screen_x, screen_y), radius + 2, 2)
                
                # Draw individual
                pygame.draw.circle(self.screen, ind.color, (screen_x, screen_y), radius)
                
                # Predator marker
                if ind.is_predator():
                    pygame.draw.circle(self.screen, (255, 0, 0),
                                     (screen_x, screen_y), radius // 2)
                
                # Hunger bar
                if ind.individual.hunger < 50:
                    bar_width = int(10 * self.zoom)
                    bar_height = int(2 * self.zoom)
                    hunger_ratio = ind.individual.hunger / 100.0
                    pygame.draw.rect(self.screen, (255, 0, 0),
                                   (screen_x - bar_width // 2,
                                    screen_y - radius - int(5 * self.zoom),
                                    int(bar_width * hunger_ratio), bar_height))
                
                # Target line
                if ind.exploration_timer > 0 and ind.target_position:
                    target_x = int((ind.target_position.x - self.camera_x) * self.zoom)
                    target_y = int((ind.target_position.y - self.camera_y) * self.zoom)
                    pygame.draw.line(self.screen, (255, 255, 0),
                                   (screen_x, screen_y), (target_x, target_y), 1)
    
    def draw_ui(self):
        """Draw UI information."""
        ui_y = self.screen_height - 95
        pygame.draw.rect(self.screen, (30, 30, 30), (0, ui_y, self.screen_width, 95))
        
        alive = [ind for ind in self.population if ind.is_alive]
        herbivores = sum(1 for ind in alive if ind.diet_type == DietType.HERBIVORE)
        carnivores = sum(1 for ind in alive if ind.diet_type == DietType.CARNIVORE)
        omnivores = sum(1 for ind in alive if ind.diet_type == DietType.OMNIVORE)
        
        if alive:
            avg_intelligence = sum(ind.intelligence for ind in alive) / len(alive)
            avg_size = sum(ind.size for ind in alive) / len(alive)
        else:
            avg_intelligence = avg_size = 0
        
        # Column 1
        texts = [
            f"Gen: {self.generation}  Season: {self.get_season_name()}",
            f"Pop: {len(alive)} (H:{herbivores} C:{carnivores} O:{omnivores})",
            f"Avg Intelligence: {avg_intelligence:.2f}  Avg Size: {avg_size:.2f}"
        ]
        
        for i, text in enumerate(texts):
            surface = self.font_small.render(text, True, (255, 255, 255))
            self.screen.blit(surface, (10, ui_y + 5 + i * 22))
        
        # Controls
        controls = "SPACE:Pause T:Terrain CLICK:Select WASD:Camera +-:Zoom F:Unfollow F5:Save F9:Load"
        surface = self.font_small.render(controls, True, (200, 200, 200))
        self.screen.blit(surface, (10, ui_y + 72))
        
        # Selected individual info
        if self.selected_individual and self.selected_individual.is_alive:
            self.draw_individual_info()
    
    def draw_individual_info(self):
        """Draw detailed info about selected individual."""
        ind = self.selected_individual
        if not ind or not ind.is_alive:
            return
        
        panel_x = self.screen_width - 250
        panel_y = 10
        panel_width = 240
        panel_height = 260
        
        # Background
        pygame.draw.rect(self.screen, (40, 40, 40), (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(self.screen, (100, 100, 100), (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title = self.font_medium.render("Selected Individual", True, (255, 255, 0))
        self.screen.blit(title, (panel_x + 10, panel_y + 5))
        
        # Stats
        stats = [
            f"Diet: {ind.diet_type.name}",
            f"Age: {ind.individual.age}  Hunger: {ind.individual.hunger:.1f}",
            f"Strength: {ind.individual.strength:.2f}",
            f"Speed: {ind.individual.speed:.2f}",
            f"Intelligence: {ind.intelligence:.2f}",
            f"Size: {ind.size:.2f}",
            f"Kindness: {ind.individual.kindness:.2f}",
            f"Violence: {ind.individual.violence:.2f}",
            f"Camouflage: {ind.camouflage:.2f}",
            f"Defense: {ind.defense:.2f}",
            f"Herd Bonus: {ind.herd_bonus:.2f}",
            f"Kills: {ind.kills}  Defenses: {ind.successful_defenses}",
            f"Stored Food: {ind.individual.stored_food}"
        ]
        
        for i, stat in enumerate(stats):
            surface = self.font_small.render(stat, True, (255, 255, 255))
            self.screen.blit(surface, (panel_x + 10, panel_y + 35 + i * 18))
    
    def update(self):
        """Update simulation state."""
        if self.paused:
            return
        
        # Update season
        self.season_counter += 1
        if self.season_counter >= self.season_length:
            self.season_counter = 0
            self.season = (self.season + 1) % 4
        
        # Regenerate landscape
        regen_rate = 0.01 * self.get_season_multiplier()
        self.landscape.regenerate_all(regen_rate)
        
        # Age individuals every 60 frames
        if pygame.time.get_ticks() % 60 == 0:
            for ind in self.population:
                if ind.is_alive:
                    ind.individual.age_one_turn()
                    
                    # Larger individuals need more food
                    if ind.size > 1.2:
                        ind.individual.hunger -= 1
                    
                    if ind.individual.hunger < 30 and ind.individual.stored_food > 0:
                        ind.individual.consume_stored_food()
        
        # Remove dead
        self.population = [ind for ind in self.population if ind.is_alive]
        
        # Calculate herd bonuses for all herbivores
        for ind in self.population:
            if ind.is_alive:
                ind.calculate_herd_bonus(self.population)
        
        # Movement and behavior
        for ind in self.population:
            if ind.is_alive:
                ind.decide_movement(self.landscape, self.population)
                ind.move_towards_target(self.landscape)
                
                # Predators hunt, others gather
                if ind.is_predator() and ind.individual.hunger < 70:
                    self._try_hunt(ind)
                else:
                    ind.try_collect_food(self.landscape, self.get_season_multiplier())
                
                ind.check_survival(self.landscape)
        
        # Social interactions every 120 frames
        if pygame.time.get_ticks() % 120 == 0:
            self._handle_social_interactions()
        
        # Generation advancement every 600 frames
        if pygame.time.get_ticks() % 600 == 0:
            self.advance_generation()
        
        # Update camera
        self._update_camera()
    
    def _try_hunt(self, predator: VisualIndividual):
        """Predator tries to hunt nearby prey with herd defense."""
        nearby_prey = [ind for ind in self.population
                      if ind.is_alive and predator.can_hunt(ind)
                      and abs(ind.position.x - predator.position.x) < 50
                      and abs(ind.position.y - predator.position.y) < 50]
        
        if nearby_prey:
            # Target closest prey
            prey = min(nearby_prey, key=lambda p:
                      ((p.position.x - predator.position.x)**2 +
                       (p.position.y - predator.position.y)**2)**0.5)
            
            # Find herbivores near the prey for herd defense
            nearby_herbivores = [ind for ind in self.population
                               if ind != prey and ind.is_alive and ind.is_prey()
                               and abs(ind.position.x - prey.position.x) < 40
                               and abs(ind.position.y - prey.position.y) < 40]
            
            predator.hunt(prey, nearby_herbivores)
    
    def _update_camera(self):
        """Update camera position."""
        if self.follow_individual and self.follow_individual.is_alive:
            # Smooth follow
            target_x = self.follow_individual.position.x - self.screen_width / (2 * self.zoom)
            target_y = self.follow_individual.position.y - (self.screen_height - 100) / (2 * self.zoom)
            self.camera_x += (target_x - self.camera_x) * 0.1
            self.camera_y += (target_y - self.camera_y) * 0.1
        
        # Clamp camera
        self.camera_x = max(0, min(self.landscape.width - self.screen_width / self.zoom, self.camera_x))
        self.camera_y = max(0, min(self.landscape.height - (self.screen_height - 100) / self.zoom, self.camera_y))
    
    def _handle_social_interactions(self):
        """Handle food sharing and attacks between individuals."""
        alive_pop = [ind for ind in self.population if ind.is_alive]
        
        # Kind individuals share food
        for ind in alive_pop:
            if ind.individual.kindness > 0.6 and ind.individual.stored_food > 0:
                # Find hungry individuals nearby
                hungry = [other for other in alive_pop
                         if other != ind and other.individual.hunger < 50
                         and abs(other.position.x - ind.position.x) < 50
                         and abs(other.position.y - ind.position.y) < 50]
                if hungry:
                    recipient = random.choice(hungry)
                    ind.individual.share_food(recipient.individual)
        
        # Violent individuals attack for food
        for attacker in alive_pop:
            if attacker.individual.violence > 0.6 and attacker.individual.stored_food == 0:
                # Find victims with stored food nearby
                victims = [other for other in alive_pop
                          if other != attacker and other.individual.stored_food > 0
                          and abs(other.position.x - attacker.position.x) < 50
                          and abs(other.position.y - attacker.position.y) < 50]
                if victims:
                    victim = random.choice(victims)
                    
                    # Find helpers for attacker (violent individuals nearby)
                    attacker_helpers = [other for other in alive_pop
                                       if other != attacker and other != victim
                                       and other.individual.violence > 0.7
                                       and abs(other.position.x - attacker.position.x) < 30
                                       and abs(other.position.y - attacker.position.y) < 30
                                       and random.random() < 0.3]
                    
                    # Find helpers for defender (kind individuals nearby)
                    defender_helpers = [other for other in alive_pop
                                       if other != attacker and other != victim
                                       and other.individual.kindness > 0.7
                                       and abs(other.position.x - victim.position.x) < 30
                                       and abs(other.position.y - victim.position.y) < 30
                                       and random.random() < 0.4]
                    
                    # Perform attack
                    helper_individuals = [h.individual for h in attacker_helpers]
                    if defender_helpers:
                        defender_helper_individuals = [h.individual for h in defender_helpers]
                        if not victim.individual.defend_with_help(attacker.individual, defender_helper_individuals):
                            attacker.individual.attack(victim.individual, helper_individuals)
                    else:
                        attacker.individual.attack(victim.individual, helper_individuals)
    
    def advance_generation(self):
        """Advance to next generation with trait inheritance."""
        if len(self.population) < 2:
            print(f"Generation {self.generation}: Population extinct!")
            return
        
        self.generation += 1
        
        well_fed = [ind for ind in self.population
                   if ind.is_alive and ind.individual.has_eaten and ind.individual.hunger > 60]
        
        if len(well_fed) >= 2:
            offspring_count = min(len(well_fed) // 2, len(self.population) // 4)
            for _ in range(offspring_count):
                parent1 = random.choice(well_fed)
                parent2 = random.choice(well_fed)
                
                if parent1 != parent2:
                    offspring_individual = parent1.individual.reproduce(parent2.individual)
                    
                    # Position near parents
                    pos = Position(
                        (parent1.position.x + parent2.position.x) / 2 + random.randint(-20, 20),
                        (parent1.position.y + parent2.position.y) / 2 + random.randint(-20, 20)
                    )
                    pos.x = max(0, min(self.landscape.width - 1, pos.x))
                    pos.y = max(0, min(self.landscape.height - 1, pos.y))
                    
                    # Inherit diet with possible mutation
                    if random.random() < 0.1:
                        diet = random.choice(list(DietType))
                    else:
                        diet = parent1.diet_type if random.random() < 0.5 else parent2.diet_type
                    
                    # Inherit and mutate other traits
                    size = (parent1.size + parent2.size) / 2 + random.gauss(0, 0.1)
                    size = max(0.5, min(2.0, size))
                    
                    intelligence = (parent1.intelligence + parent2.intelligence) / 2 + random.gauss(0, 0.05)
                    intelligence = max(0, min(1, intelligence))
                    
                    camouflage = (parent1.camouflage + parent2.camouflage) / 2 + random.gauss(0, 0.05)
                    camouflage = max(0, min(1, camouflage))
                    
                    defense = (parent1.defense + parent2.defense) / 2 + random.gauss(0, 0.05)
                    defense = max(0, min(1, defense))
                    
                    temp_adapt = (parent1.temperature_adaptation + parent2.temperature_adaptation) / 2
                    temp_adapt += random.gauss(0, 0.1)
                    temp_adapt = max(-1, min(1, temp_adapt))
                    
                    offspring = VisualIndividual(
                        offspring_individual, pos,
                        temperature_adaptation=temp_adapt,
                        diet_type=diet,
                        size=size,
                        intelligence=intelligence,
                        camouflage=camouflage,
                        defense=defense
                    )
                    self.population.append(offspring)
        
        self.print_stats()
    
    def print_stats(self):
        """Print generation statistics."""
        alive = [ind for ind in self.population if ind.is_alive]
        if not alive:
            return
        
        herbivores = sum(1 for ind in alive if ind.diet_type == DietType.HERBIVORE)
        carnivores = sum(1 for ind in alive if ind.diet_type == DietType.CARNIVORE)
        omnivores = sum(1 for ind in alive if ind.diet_type == DietType.OMNIVORE)
        
        print(f"\nGeneration {self.generation} - {self.get_season_name()}:")
        print(f"  Population: {len(alive)} (H:{herbivores} C:{carnivores} O:{omnivores})")
        print(f"  Avg Intelligence: {sum(ind.intelligence for ind in alive) / len(alive):.3f}")
        print(f"  Avg Size: {sum(ind.size for ind in alive) / len(alive):.3f}")
        print(f"  Avg Violence: {sum(ind.individual.violence for ind in alive) / len(alive):.3f}")
    
    def save_simulation(self, filename: str = "simulation_save.pkl"):
        """Save simulation state."""
        save_data = {
            'population': self.population,
            'generation': self.generation,
            'season': self.season
        }
        with open(filename, 'wb') as f:
            pickle.dump(save_data, f)
        print(f"Simulation saved to {filename}")
    
    def load_simulation(self, filename: str = "simulation_save.pkl"):
        """Load simulation state."""
        try:
            with open(filename, 'rb') as f:
                save_data = pickle.load(f)
            self.population = save_data['population']
            self.generation = save_data['generation']
            self.season = save_data['season']
            print(f"Simulation loaded from {filename}")
        except FileNotFoundError:
            print(f"Save file {filename} not found")
    
    def run(self):
        """Main simulation loop."""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.paused = not self.paused
                    elif event.key == pygame.K_t:
                        self.show_terrain = not self.show_terrain
                    elif event.key == pygame.K_w:
                        self.camera_y -= 50 / self.zoom
                    elif event.key == pygame.K_s:
                        self.camera_y += 50 / self.zoom
                    elif event.key == pygame.K_a:
                        self.camera_x -= 50 / self.zoom
                    elif event.key == pygame.K_d:
                        self.camera_x += 50 / self.zoom
                    elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                        self.zoom = min(3.0, self.zoom * 1.2)
                    elif event.key == pygame.K_MINUS:
                        self.zoom = max(0.5, self.zoom / 1.2)
                    elif event.key == pygame.K_f:
                        self.follow_individual = None
                    elif event.key == pygame.K_F5:
                        self.save_simulation()
                    elif event.key == pygame.K_F9:
                        self.load_simulation()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_click(event.pos)
            
            self.screen.fill((0, 0, 0))
            self.draw_landscape()
            self.draw_individuals()
            self.draw_ui()
            
            self.update()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()


def main():
    """Run the enhanced visual simulation."""
    print("=" * 60)
    print("ENHANCED EVOLUTION SIMULATION")
    print("=" * 60)
    print("\nControls:")
    print("  SPACE      - Pause/Resume simulation")
    print("  T          - Toggle terrain view")
    print("  WASD       - Move camera")
    print("  +/-        - Zoom in/out")
    print("  F          - Stop following individual")
    print("  F5         - Save simulation")
    print("  F9         - Load simulation")
    print("  Left Click - Select and follow individual")
    print("\nFeatures:")
    print("  • Predator-Prey Dynamics (Red=Carnivore, Green=Herbivore, Yellow=Omnivore)")
    print("  • Resource Depletion & Regeneration")
    print("  • Intelligence & Size Evolution")
    print("  • Camouflage for prey")
    print("  • Seasonal food availability")
    print("  • Click individuals to see detailed stats")
    print("=" * 60)
    print("\nStarting simulation...\n")
    
    sim = VisualSimulation(width=1000, height=700, population_size=40)
    sim.run()


if __name__ == "__main__":
    main()

# Made with Bob - Enhanced Edition