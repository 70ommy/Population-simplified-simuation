# Enhanced Evolution Simulation - New Features

## Overview
The visual simulation has been significantly enhanced with new evolutionary mechanics, interactive features, and improved visualization. This document describes all the new features implemented.

## 🛡️ **NEW: Herbivore Defense System**

Herbivores are no longer defenseless! They now have multiple defense mechanisms:

### Defense Trait (0-1)
- Inheritable trait that improves survival against predators
- Adds 0.8x to defense score during hunts
- Evolves over generations through natural selection

### Herd Defense
- **Safety in Numbers**: Herbivores gain defense bonuses when near other herbivores
- Each nearby herbivore (within 40 units) adds +0.2 to defense (max +1.0)
- Encourages herbivores to stay together for protection
- Calculated dynamically each frame

### Size-Based Defense
- Larger prey are harder to take down
- Size difference adds to defense score
- Creates trade-off: larger = safer but needs more food

### Hunt Mechanics
Predator success now depends on:
- **Predator**: Strength + Speed
- **Prey**: Speed + Camouflage×0.5 + Defense×0.8 + Herd Bonus + Size Advantage

### Failed Hunt Consequences
When prey successfully defends:
- Predator gets marked as dangerous (red outline)
- Predator's speed reduced by 15% (stacks up to 50%)
- Prey's successful_defenses counter increases
- Creates risk for unsuccessful predators

### Observable Behaviors
- Herbivores cluster together for protection
- Isolated herbivores are more vulnerable
- High-defense herbivores survive better
- Predators must be significantly stronger to succeed
- Failed hunts weaken predators over time

## 🎮 Interactive Features

### Click-to-Inspect Individuals
- **Left-click** on any individual to select and view detailed statistics
- Selected individuals are highlighted with a yellow circle
- A detailed stats panel appears on the right side showing:
  - Diet type (Herbivore/Carnivore/Omnivore)
  - Age and hunger levels
  - All trait values (strength, speed, intelligence, size, etc.)
  - Kill count (for predators)
  - Stored food

### Camera Controls
- **WASD Keys**: Move the camera around the world
- **+/- Keys**: Zoom in and out (0.5x to 3.0x)
- **F Key**: Stop following the selected individual
- **Auto-follow**: When you click an individual, the camera smoothly follows them

### Save/Load System
- **F5**: Save the current simulation state to `simulation_save.pkl`
- **F9**: Load a previously saved simulation
- Preserves population, generation, and season data

## 🦁 Predator-Prey Dynamics

### Diet Types
Individuals are assigned one of three diet types based on their violence trait:

1. **Herbivores** (Green) - Violence < 0.3
   - Gather food from terrain
   - Avoid predators
   - Cannot hunt

2. **Carnivores** (Red) - Violence > 0.7
   - Hunt other individuals for food
   - Don't gather plant food
   - Marked with a red center dot
   - Get double nutrition from successful hunts

3. **Omnivores** (Yellow) - Violence 0.3-0.7
   - Can both hunt and gather
   - Balanced survival strategy

### Hunting Mechanics
- Predators actively seek prey within 50 units
- Hunt success depends on:
  - Predator's strength + speed
  - Prey's speed + camouflage
- Successful hunts provide 2x food (two eat_food() calls)
- Predators track their kill count

### Prey Behavior
- Herbivores and omnivores actively avoid predators
- Movement decisions penalize positions near predators (-80 score)
- Camouflage trait helps prey escape hunters

## 🧬 New Evolutionary Traits

### Intelligence (0-1)
- Affects pathfinding quality (more samples, better decisions)
- Increases search radius for food/prey
- Inherited from parents with small mutations
- Displayed in individual info panel

### Size (0.5-2.0)
- Affects visual appearance (larger circles)
- Larger individuals:
  - Need more food (extra hunger drain)
  - Deplete resources faster
  - Are more visible
- Smaller individuals:
  - Find food more easily
  - More efficient foragers

### Camouflage (0-1)
- Helps prey avoid predators
- Reduces chance of successful hunts
- Inherited and can evolve over generations

### Diet Type Inheritance
- 90% chance to inherit parent's diet
- 10% chance of mutation to random diet
- Allows populations to adapt to food availability

## 🌍 Environmental Systems

### Resource Depletion & Regeneration
- Terrain cells have `current_food` (0-1) that depletes when harvested
- Depletion amount based on individual size
- Food regenerates slowly over time (0.01 per frame)
- Regeneration rate affected by season
- Visible in terrain coloring (darker = depleted)

### Seasonal Effects
Enhanced seasonal system with food multipliers:
- **Spring**: 1.2x food availability
- **Summer**: 1.5x food availability  
- **Fall**: 1.0x food availability
- **Winter**: 0.5x food availability

Seasons affect:
- Food collection success rate
- Resource regeneration speed
- Population survival

## 📊 Enhanced UI

### Main UI Panel (Bottom)
- Generation and current season
- Population breakdown by diet type (H/C/O counts)
- Average intelligence and size statistics
- Comprehensive control hints

### Individual Info Panel (Right)
Appears when an individual is selected:
- Complete trait breakdown
- Real-time hunger and age
- Diet type and behavior stats
- Performance metrics (kills, stored food)

### Visual Indicators
- **Yellow highlight**: Selected individual
- **Red outline**: Dangerous individuals (failed attacks)
- **Red center dot**: Carnivores/predators
- **Hunger bars**: Show when hunger < 50
- **Yellow lines**: Movement targets
- **Color coding**: Diet-based coloring system

## 🎯 Gameplay Observations

### Emergent Behaviors

1. **Predator-Prey Cycles**
   - Carnivore populations boom when prey is abundant
   - Overhunting leads to prey extinction
   - Carnivores then starve without food source
   - Omnivores often survive as generalists

2. **Resource Management**
   - Overgrazing depletes local food sources
   - Forces migration to fresh areas
   - Creates natural population distribution

3. **Trait Evolution**
   - Intelligence tends to increase (better survival)
   - Size evolves based on food availability
   - Camouflage increases in prey populations
   - Diet types shift based on ecosystem balance

4. **Seasonal Adaptation**
   - Winter creates population bottlenecks
   - Only well-adapted individuals survive
   - Spring/Summer allow population recovery

## 🔧 Technical Improvements

### Performance
- Camera culling (off-screen individuals not drawn)
- Zoom-based level of detail
- Efficient spatial queries for nearby individuals

### Code Structure
- `DietType` enum for clear diet classification
- Enhanced `Terrain` class with depletion mechanics
- Modular hunting and gathering systems
- Separate camera update logic

### Data Persistence
- Pickle-based save/load system
- Preserves all individual traits and states
- Maintains simulation continuity

## 🎮 How to Play

1. **Start the simulation**: `python visual_simulation.py`
2. **Observe**: Watch predator-prey dynamics unfold
3. **Interact**: Click individuals to inspect their traits
4. **Navigate**: Use WASD and zoom to explore the world
5. **Experiment**: 
   - Save interesting populations
   - Watch how traits evolve
   - See which strategies succeed

## 📈 Future Enhancement Ideas

The following features were designed but not yet implemented:

- **Group Formation**: Social bonding and cooperative behavior
- **Weather Events**: Storms, droughts, and disasters
- **Disease System**: Contagious illnesses and immunity
- **Data Visualization**: Real-time graphs of trait evolution
- **Visual Effects**: Particle effects for births, deaths, hunts
- **Sound Design**: Audio feedback for events

## 🐛 Known Behaviors

- Carnivore-only populations will eventually starve
- Herbivore-only populations are stable but less dynamic
- Omnivores provide the most balanced gameplay
- Winter can cause rapid population crashes
- Resource depletion creates natural migration patterns

## 💡 Tips for Interesting Simulations

1. **Watch the diet distribution** - Balanced ecosystems are most stable
2. **Follow high-intelligence individuals** - They make better decisions
3. **Observe seasonal transitions** - Winter is the great filter
4. **Track kill counts** - Successful predators dominate
5. **Save before winter** - Preserve interesting populations

---

**Made with Bob - Enhanced Edition**