# Evolution Simulation

A sophisticated genomic evolution simulator that models natural selection, social behavior, and environmental adaptation through both console-based and visual interfaces.

## 🧬 Overview

This project simulates evolutionary dynamics in a population of individuals with genetic traits. Watch as populations evolve over generations, adapting to environmental pressures, seasonal changes, and predator-prey relationships.

## ✨ Features

### Core Simulation (`main.py`)
- **Genetic Traits**: Strength, speed, stamina, kindness, violence, and curiosity
- **Natural Selection**: Only well-fed individuals reproduce
- **Social Dynamics**: Food sharing, cooperative defense, and violent attacks
- **Seasonal Changes**: Food availability varies with Spring, Summer, Fall, and Winter
- **Age & Hunger**: Individuals must manage resources to survive
- **Trait Inheritance**: Offspring inherit parent traits with mutations

### Visual Simulation (`visual_simulation.py`)
- **Interactive 2D World**: Explore a procedurally generated landscape
- **Predator-Prey Dynamics**: Carnivores, herbivores, and omnivores
- **Environmental Factors**: Temperature zones, terrain height, food richness
- **Resource Management**: Food depletion and regeneration
- **Advanced Traits**: Intelligence, size, camouflage, and defense
- **Herd Defense**: Herbivores gain protection when grouped together
- **Real-time Statistics**: Track population metrics and individual details

## 🎮 Interactive Features

### Controls
- **SPACE**: Pause/Resume simulation
- **T**: Toggle terrain view
- **WASD**: Move camera
- **+/-**: Zoom in/out
- **F**: Stop following individual
- **F5**: Save simulation state
- **F9**: Load saved simulation
- **Left Click**: Select and follow individual

### Visual Indicators
- **Green**: Herbivores (peaceful plant-eaters)
- **Red**: Carnivores (predators)
- **Yellow**: Omnivores (flexible diet)
- **Yellow Outline**: Selected individual
- **Red Outline**: Dangerous individual (failed attack)
- **Hunger Bars**: Appear when hunger < 50%

## 🚀 Getting Started

### Prerequisites
- Python 3.14 or higher
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/evolution-simulation.git
cd evolution-simulation
```

2. Install dependencies:
```bash
pip install -e .
```

Or manually:
```bash
pip install pygame>=2.5.0 numpy>=1.26.0
```

### Running the Simulations

**Console Simulation:**
```bash
python main.py
```

**Visual Simulation:**
```bash
python visual_simulation.py
```

## 📊 How It Works

### Genetic Evolution
1. Individuals start with random traits (0-1 range)
2. They compete for limited food resources
3. Well-fed individuals reproduce, passing traits to offspring
4. Mutations introduce variation
5. Natural selection favors successful trait combinations

### Predator-Prey Dynamics
- **Carnivores** hunt other individuals for food
- **Herbivores** gather plant food and avoid predators
- **Omnivores** can both hunt and gather
- Hunt success depends on strength, speed, camouflage, and herd defense

### Environmental Adaptation
- Temperature zones affect survival
- Seasonal changes impact food availability
- Resource depletion forces migration
- Terrain characteristics influence movement

## 🔬 Emergent Behaviors

Watch for these fascinating patterns:

1. **Population Cycles**: Predator and prey populations oscillate
2. **Trait Evolution**: Intelligence and size adapt to conditions
3. **Social Clustering**: Herbivores group for protection
4. **Seasonal Bottlenecks**: Winter creates survival pressure
5. **Resource Migration**: Populations move to fresh food sources

## 📁 Project Structure

```
evolution-simulation/
├── main.py                    # Core console simulation
├── visual_simulation.py       # Interactive visual simulation
├── pyproject.toml            # Project dependencies
├── README.md                 # This file
├── ENHANCED_FEATURES.md      # Detailed feature documentation
├── VISUAL_SIMULATION.md      # Visual simulation guide
├── BOB.md                    # Development guidelines
├── .gitignore               # Git ignore rules
└── .python-version          # Python version specification
```

## 📖 Documentation

- **[ENHANCED_FEATURES.md](ENHANCED_FEATURES.md)**: Complete feature list and mechanics
- **[VISUAL_SIMULATION.md](VISUAL_SIMULATION.md)**: Visual simulation guide
- **[BOB.md](BOB.md)**: Development and research guidelines

## 🎯 Use Cases

- **Educational**: Learn about evolution and natural selection
- **Research**: Study emergent behaviors in complex systems
- **Entertainment**: Watch fascinating population dynamics unfold
- **Experimentation**: Test evolutionary hypotheses

## 🤝 Contributing

This is a research project focused on genomic evolution simulation. New ideas are welcome! Please:

1. Follow the guidelines in `BOB.md`
2. Keep code clean and well-documented
3. Propose new features before implementing
4. Test thoroughly before submitting

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with Python, Pygame, and NumPy
- Inspired by evolutionary biology and artificial life research
- Made with Bob

## 🐛 Known Behaviors

- Carnivore-only populations eventually starve without prey
- Herbivore-only populations are stable but less dynamic
- Winter can cause rapid population crashes
- Resource depletion creates natural migration patterns

## 💡 Tips

1. **Balance is key**: Mixed populations are most stable
2. **Watch intelligence**: Smarter individuals make better decisions
3. **Observe seasons**: Winter is the great evolutionary filter
4. **Track predators**: Successful hunters dominate ecosystems
5. **Save interesting runs**: Preserve fascinating populations with F5

## 📧 Contact

For questions, suggestions, or collaboration opportunities, please open an issue on GitHub.

---

**Made with Bob** - A genomic evolution research project