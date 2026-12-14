# Pixel Racing

A retro top-down 2D arcade highway racing game built with **Python 3** and **Pygame**.

## Features
- **3 Distinct Racing Environments across 6 Levels**: City (`Metro Outskirts`, `Neon Downtown`), Desert (`Sunbaked Dunes`, `Canyon Scorcher`), and Forest (`Pinewood Pass`, `Redwood Apex`).
- **Multiple Difficulty Modes**: `Easy`, `Normal`, and `Hard` scaling traffic speed, spawn density, fuel burn, and AI rival aggression.
- **Pixel Garage & Unlockable Cars**: Spend collected coins to unlock and drive 5 distinct cars (`Street Blazer`, `Azure Volt`, `Desert Viper`, `Forest Rally`, `Apex Phantom`).
- **Dynamic Gameplay Systems**:
  - Graphical retro speedometer + digital KM/H readout
  - Health & damage system with sparks, smoke, and screen shake
  - Fuel gauge with highway fuel cans
  - Nitro boost (`SPACE` / `SHIFT`) with exhaust flames and speed lines
  - AI traffic, freight trucks, police interceptors, rival racers, cones, barriers, and oil slicks
- **Retro Audio & Procedural Assets**: Automatically generates pixel-art PNG sprites (`assets/images/`), chiptune music & SFX WAVs (`assets/sounds/`), and local high-score/unlock persistence (`data/highscore.json`).

## Controls
| Key | Action |
|---|---|
| `UP` / `W` | Accelerate |
| `DOWN` / `S` | Brake |
| `LEFT` / `A` | Steer Left |
| `RIGHT` / `D` | Steer Right |
| `SPACE` / `SHIFT` | Nitro Boost |
| `ESC` | Pause / Resume |

## Project Structure
```text
Pixel-Racing/
├── main.py            # Main game loop, transitions, collisions, state machine
├── player.py          # Player car physics, nitro, health, fuel, skid marks
├── enemy.py           # AI traffic, trucks, police, rival lane-changing logic
├── settings.py        # Constants, car catalog, save/load, asset & audio generator
├── levels.py          # 6 levels across City, Desert, and Forest themes
├── road.py            # Scrolling highway, lane markings, curbs, roadside scenery
├── powerups.py        # Coins, fuel, nitro, repair kits, obstacles, particles
├── menu.py            # Main Menu, Garage, Instructions, Pause, HUD, Game Over
├── requirements.txt   # Python dependencies
├── README.md          # Documentation
├── assets/
│   ├── images/        # Auto-generated pixel-art sprites
│   ├── sounds/        # Auto-generated chiptune BGM and retro SFX
│   └── fonts/         # Optional custom fonts folder
└── data/
    └── highscore.json # Local save data (high scores, coins, unlocked cars)
```

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the game:
   ```bash
   python main.py
   ```
