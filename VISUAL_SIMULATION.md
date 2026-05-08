# Visual Evolution Simulation

A graphical representation of the genomic evolution simulation with spatial behavior and environmental factors.

## Features

### Landscape System
- **Terrain Generation**: Procedurally generated landscape with varying characteristics
- **Height Map**: Affects movement difficulty and food availability
- **Temperature Zones**: Range from -1 (cold) to +1 (hot)
  - Blue areas: Cold zones
  - Red areas: Hot zones
  - Green areas: Temperate zones with high food richness

### Individual Behavior
- **Spatial Movement**: Individuals move across the 2D landscape
- **Curiosity-Driven Exploration**: High curiosity individuals explore risky areas with potential rewards
- **Temperature Adaptation**: Each individual has a temperature tolerance (-1 to 1)
- **Survival Mechanics**: Death occurs when temperature difference exceeds tolerance threshold

### Visual Representation
- **Individual Colors**: RGB values represent traits
  - Red channel: Violence
  - Green channel: Kindness
  - Blue channel: Curiosity
- **Size**: Circle radius represents strength
- **Movement Lines**: Yellow lines show current target destination

## Controls

- **SPACE**: Pause/Resume simulation
- **T**: Toggle terrain view on/off
- **Close Window**: Exit simulation

## Running the Simulation

```bash
python visual_simulation.py
```

## How It Works

1. **Initialization**: 30 individuals spawn in the center of the map with random traits
2. **Movement Phase**: Each individual decides where to move based on:
   - Food richness of nearby areas
   - Temperature risk vs. adaptation
   - Curiosity level (affects willingness to explore risky zones)
   - Population density (avoid crowded areas)
3. **Food Collection**: Individuals attempt to collect food at their location
4. **Survival Check**: Temperature extremes can kill unadapted individuals
5. **Generation Advance**: Every 300 frames (~5 seconds at 60 FPS):
   - Only individuals who found food survive
   - Survivors reproduce to create next generation
   - Offspring inherit traits with mutations
   - Temperature adaptation evolves over generations

## Key Observations

- **Curiosity Evolution**: Watch how curiosity levels change as individuals explore
- **Temperature Adaptation**: Population adapts to survive in different climate zones
- **Spatial Patterns**: Individuals cluster in favorable areas or spread based on curiosity
- **Population Dynamics**: Track alive count and fed individuals in real-time

## Statistics Display

The UI shows:
- Current generation number
- Population count (alive individuals)
- Fed count (individuals who found food)
- Console output shows average curiosity and temperature adaptation per generation

## Made with Bob