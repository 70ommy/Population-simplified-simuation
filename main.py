import random
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Individual:
    """Represents an individual with genetic traits."""
    strength: float
    speed: float
    stamina: float
    kindness: float
    violence: float
    curiosity: float
    age: int = 0
    hunger: float = 100.0  # 0-100, dies at 0
    stored_food: int = 0  # 0-1 extra food
    has_eaten: bool = False
    max_age: int = 100  # Dies at this age
    failed_attack_penalty: float = 0.0  # Speed reduction from failed attacks
    is_dangerous: bool = False  # Marked as dangerous after failed attack
    
    @classmethod
    def random(cls):
        """Create an individual with random traits (0-1 range)."""
        return cls(
            strength=random.random(),
            speed=random.random(),
            stamina=random.random(),
            kindness=random.random(),
            violence=random.random(),
            curiosity=random.random()
        )
    
    def is_alive(self) -> bool:
        """Check if individual is alive based on age and hunger."""
        return self.age < self.max_age and self.hunger > 0
    
    def age_one_turn(self):
        """Age the individual and decrease hunger."""
        self.age += 1
        self.hunger -= 5.0  # Lose 5 hunger per turn
        if self.hunger < 0:
            self.hunger = 0
        # Gradually recover from failed attack penalty
        if self.failed_attack_penalty > 0:
            self.failed_attack_penalty = max(0, self.failed_attack_penalty - 0.05)
            if self.failed_attack_penalty == 0:
                self.is_dangerous = False
    
    def get_effective_speed(self) -> float:
        """Get speed after applying penalties."""
        return max(0.1, self.speed - self.failed_attack_penalty)
    
    def eat_food(self):
        """Consume food to restore hunger."""
        self.hunger = min(100.0, self.hunger + 50.0)
        self.has_eaten = True
    
    def store_food(self) -> bool:
        """Try to store extra food. Returns True if successful."""
        if self.stored_food < 1:
            self.stored_food = 1
            return True
        return False
    
    def consume_stored_food(self):
        """Consume stored food if available."""
        if self.stored_food > 0:
            self.stored_food = 0
            self.eat_food()
    
    def share_food(self, recipient: 'Individual') -> bool:
        """Share stored food with another individual. Returns True if shared."""
        if self.stored_food > 0 and recipient.hunger < 50:
            self.stored_food = 0
            recipient.eat_food()
            return True
        return False
    
    def attack(self, victim: 'Individual', helpers: Optional[List['Individual']] = None) -> bool:
        """Attack another individual to steal food and kill them. Returns True if successful."""
        if helpers is None:
            helpers = []
        
        # Calculate attacker strength (self + violent helpers)
        attacker_strength = self.strength + self.violence * 0.5
        for helper in helpers:
            attacker_strength += helper.strength * 0.5 + helper.violence * 0.3
        
        # Calculate defender strength (victim + kind helpers)
        defender_strength = victim.strength + victim.stamina * 0.3
        
        # Attack succeeds if attacker is stronger
        if attacker_strength > defender_strength:
            # Steal stored food and kill victim
            if victim.stored_food > 0:
                self.stored_food = victim.stored_food
                victim.stored_food = 0
            # Kill the victim by setting hunger to 0
            victim.hunger = 0
            return True
        else:
            # Failed attack - apply penalties
            self.failed_attack_penalty = min(0.5, self.failed_attack_penalty + 0.2)  # Max 50% speed reduction
            self.is_dangerous = True
            return False
    
    def defend_with_help(self, attacker: 'Individual', helpers: List['Individual']) -> bool:
        """Defend against attack with help from others. Returns True if defense successful."""
        # Calculate defender strength (self + kind helpers)
        defender_strength = self.strength + self.stamina * 0.3
        for helper in helpers:
            defender_strength += helper.strength * 0.5 + helper.kindness * 0.3
        
        # Calculate attacker strength
        attacker_strength = attacker.strength + attacker.violence * 0.5
        
        # Defense succeeds if defender is stronger
        if defender_strength > attacker_strength:
            # Successful defense - mark attacker as dangerous
            attacker.failed_attack_penalty = min(0.5, attacker.failed_attack_penalty + 0.2)
            attacker.is_dangerous = True
            return True
        return False
    
    def compete_for_food(self, opponent: 'Individual') -> bool:
        """Compete against another individual for food. Returns True if wins."""
        self_score = (self.strength * 0.3 +
                     self.speed * 0.3 +
                     self.violence * 0.2 +
                     self.stamina * 0.2)
        opponent_score = (opponent.strength * 0.3 +
                         opponent.speed * 0.3 +
                         opponent.violence * 0.2 +
                         opponent.stamina * 0.2)
        return self_score > opponent_score
    
    def reproduce(self, partner: 'Individual') -> 'Individual':
        """Reproduce with another individual, creating offspring with mixed traits."""
        offspring = Individual(
            strength=(self.strength + partner.strength) / 2 + random.gauss(0, 0.1),
            speed=(self.speed + partner.speed) / 2 + random.gauss(0, 0.1),
            stamina=(self.stamina + partner.stamina) / 2 + random.gauss(0, 0.1),
            kindness=(self.kindness + partner.kindness) / 2 + random.gauss(0, 0.1),
            violence=(self.violence + partner.violence) / 2 + random.gauss(0, 0.1),
            curiosity=(self.curiosity + partner.curiosity) / 2 + random.gauss(0, 0.1)
        )
        # Clamp traits to valid range
        offspring.strength = max(0, min(1, offspring.strength))
        offspring.speed = max(0, min(1, offspring.speed))
        offspring.stamina = max(0, min(1, offspring.stamina))
        offspring.kindness = max(0, min(1, offspring.kindness))
        offspring.violence = max(0, min(1, offspring.violence))
        offspring.curiosity = max(0, min(1, offspring.curiosity))
        return offspring
    
    def __repr__(self):
        return (f"Individual(str={self.strength:.2f}, spd={self.speed:.2f}, "
                f"sta={self.stamina:.2f}, kind={self.kindness:.2f}, "
                f"vio={self.violence:.2f}, cur={self.curiosity:.2f})")


class Habitat:
    """Simulated habitat with limited food resources and seasonal changes."""
    
    def __init__(self, food_amount: int):
        self.base_food_amount = food_amount
        self.food_amount = food_amount
        self.season = 0  # 0=Spring, 1=Summer, 2=Fall, 3=Winter
        self.season_counter = 0
        self.season_length = 10  # Generations per season
    
    def advance_season(self):
        """Advance to next season and adjust food availability."""
        self.season_counter += 1
        if self.season_counter >= self.season_length:
            self.season_counter = 0
            self.season = (self.season + 1) % 4
            
            # Adjust food based on season
            if self.season == 0:  # Spring
                self.food_amount = int(self.base_food_amount * 1.2)
            elif self.season == 1:  # Summer
                self.food_amount = int(self.base_food_amount * 1.5)
            elif self.season == 2:  # Fall
                self.food_amount = int(self.base_food_amount * 1.0)
            elif self.season == 3:  # Winter
                self.food_amount = int(self.base_food_amount * 0.5)
    
    def get_season_name(self) -> str:
        """Get current season name."""
        seasons = ["Spring", "Summer", "Fall", "Winter"]
        return seasons[self.season]
    
    def distribute_food(self, population: List[Individual]) -> None:
        """Distribute food through competition and social interactions."""
        random.shuffle(population)
        
        # Reset eating status
        for individual in population:
            individual.has_eaten = False
        
        # Distribute food through competition
        fed_count = 0
        i = 0
        while fed_count < self.food_amount and i < len(population) - 1:
            individual1 = population[i]
            individual2 = population[i + 1]
            
            if individual1.compete_for_food(individual2):
                individual1.eat_food()
                # Winner might store extra food
                if random.random() < 0.3:  # 30% chance to find extra
                    individual1.store_food()
            else:
                individual2.eat_food()
                if random.random() < 0.3:
                    individual2.store_food()
            
            fed_count += 1
            i += 2
        
        # Social interactions: sharing and attacking
        self._social_interactions(population)
    
    def _social_interactions(self, population: List[Individual]) -> None:
        """Handle food sharing and attacks between individuals."""
        alive_pop = [ind for ind in population if ind.is_alive()]
        
        # Kind individuals share food
        for individual in alive_pop:
            if individual.kindness > 0.6 and individual.stored_food > 0:
                # Find hungry individuals nearby
                hungry = [ind for ind in alive_pop
                         if ind != individual and ind.hunger < 50]
                if hungry:
                    recipient = random.choice(hungry)
                    individual.share_food(recipient)
        
        # Violent individuals attack for food
        for attacker in alive_pop:
            if attacker.violence > 0.6 and attacker.stored_food == 0:
                # Find victims with stored food
                victims = [ind for ind in alive_pop
                          if ind != attacker and ind.stored_food > 0]
                if victims:
                    victim = random.choice(victims)
                    
                    # Find helpers for attacker (violent individuals)
                    attacker_helpers = [ind for ind in alive_pop
                                       if ind != attacker and ind != victim
                                       and ind.violence > 0.7
                                       and random.random() < 0.3]
                    
                    # Find helpers for defender (kind individuals)
                    defender_helpers = [ind for ind in alive_pop
                                       if ind != attacker and ind != victim
                                       and ind.kindness > 0.7
                                       and random.random() < 0.4]
                    
                    # Perform attack
                    if defender_helpers:
                        # Victim has help
                        if not victim.defend_with_help(attacker, defender_helpers):
                            attacker.attack(victim, attacker_helpers)
                    else:
                        # No help for victim
                        attacker.attack(victim, attacker_helpers)


class Simulation:
    """Main simulation controller."""
    
    def __init__(self, population_size: int, food_amount: int):
        self.population = [Individual.random() for _ in range(population_size)]
        self.habitat = Habitat(food_amount)
        self.generation = 0
    
    def run_generation(self) -> None:
        """Run one generation cycle."""
        self.generation += 1
        
        # Advance season
        self.habitat.advance_season()
        
        # Age all individuals and decrease hunger
        for individual in self.population:
            individual.age_one_turn()
            # Try to consume stored food if hungry
            if individual.hunger < 30 and individual.stored_food > 0:
                individual.consume_stored_food()
        
        # Remove dead individuals
        self.population = [ind for ind in self.population if ind.is_alive()]
        
        if len(self.population) < 2:
            print(f"Generation {self.generation}: Population extinct!")
            return
        
        # Distribute food and handle social interactions
        self.habitat.distribute_food(self.population)
        
        # Reproduction: individuals who have eaten can reproduce
        well_fed = [ind for ind in self.population if ind.has_eaten and ind.hunger > 60]
        
        if len(well_fed) >= 2:
            # Create offspring (population can grow)
            offspring_count = min(len(well_fed) // 2, len(self.population) // 4)  # Max 25% growth
            for _ in range(offspring_count):
                parent1 = random.choice(well_fed)
                parent2 = random.choice(well_fed)
                if parent1 != parent2:
                    offspring = parent1.reproduce(parent2)
                    self.population.append(offspring)
    
    def print_stats(self) -> None:
        """Print statistics about current population."""
        if not self.population:
            return
        
        avg_strength = sum(ind.strength for ind in self.population) / len(self.population)
        avg_speed = sum(ind.speed for ind in self.population) / len(self.population)
        avg_stamina = sum(ind.stamina for ind in self.population) / len(self.population)
        avg_kindness = sum(ind.kindness for ind in self.population) / len(self.population)
        avg_violence = sum(ind.violence for ind in self.population) / len(self.population)
        avg_curiosity = sum(ind.curiosity for ind in self.population) / len(self.population)
        avg_age = sum(ind.age for ind in self.population) / len(self.population)
        avg_hunger = sum(ind.hunger for ind in self.population) / len(self.population)
        stored_food_count = sum(ind.stored_food for ind in self.population)
        dangerous_count = sum(1 for ind in self.population if ind.is_dangerous)
        
        print(f"\nGeneration {self.generation} - Season: {self.habitat.get_season_name()}")
        print(f"  Population size: {len(self.population)}")
        print(f"  Food available:  {self.habitat.food_amount}")
        print(f"  Avg Age:       {avg_age:.1f}")
        print(f"  Avg Hunger:    {avg_hunger:.1f}")
        print(f"  Stored Food:   {stored_food_count}")
        print(f"  Dangerous:     {dangerous_count}")
        print(f"  Avg Strength:  {avg_strength:.3f}")
        print(f"  Avg Speed:     {avg_speed:.3f}")
        print(f"  Avg Stamina:   {avg_stamina:.3f}")
        print(f"  Avg Kindness:  {avg_kindness:.3f}")
        print(f"  Avg Violence:  {avg_violence:.3f}")
        print(f"  Avg Curiosity: {avg_curiosity:.3f}")


def main():
    population_size = 20
    food_amount = 10
    generations = 50
    
    print(f"Starting simulation with {population_size} individuals and {food_amount} food units")
    
    sim = Simulation(population_size, food_amount)
    sim.print_stats()
    
    for _ in range(generations):
        sim.run_generation()
        if len(sim.population) == 0:
            break
        if sim.generation % 10 == 0:
            sim.print_stats()
    
    sim.print_stats()


if __name__ == "__main__":
    main()

# Made with Bob
