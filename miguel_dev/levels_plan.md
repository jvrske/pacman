# Plan: levels.json (arcade rules per level) for the 42 Pac-Man

## Context

The game works, but every level plays the same: speeds, the scatter/chase timer and the edible time are fixed in the code, and there are no fruits.
`src/pacman_levels.json` has the arcade data, but most of it describes the original maze, which this project doesn't use.

The goal is a small `src/levels.json` with only the useful data, connected to the existing code in small steps.

**Who decides what**
- `config.json` (required by the subject): maze sizes, lives, base points, base edible time.
- `levels.json` (new): how each level changes those values, plus fruits, speeds and the mode schedule.

## Your decisions

| Topic | Decision |
|---|---|
| Levels | 13 entries. Level 14 and above reuse entry 13 |
| Edible time | `edible_duration` from config + seconds from levels.json (8s, 7s, 6s, 5s, 4s, 7s...) |
| Ghost combo | `points_per_ghost` from config x1, x2, x4, x8 |
| Speeds | 100% = 9.5 tiles per second. One Pac-Man speed per level |
| Fruit | At 30% and 70% of the dots eaten, on Pac-Man's start tile, for 10 seconds |
| Losing a life | Schedule restarts and the fruit disappears |
| HUD | Last 7 fruits at the bottom right. PAUSED moves to the centre of the screen |

## Step 1: create `src/levels.json`

```json
{
    "full_speed": 9.5,
    "fruit_triggers": [30, 70],
    "fruit_seconds": 10,
    "ghost_combo": [1, 2, 4, 8],
    "elroy_boost": 5,
    "levels": [
        {
            "level": 1,
            "fruit": "cherries",
            "fruit_points": 100,
            "pacman_speed": 80,
            "ghost_speed": 75,
            "edible_change": 0,
            "elroy_percent": 8,
            "mode_seconds": [7, 20, 7, 20, 5, 20, 5]
        }
    ]
}
```

All 13 entries use that same shape, with these values:

| Level | fruit | fruit_points | pacman_speed | ghost_speed | edible_change | elroy_percent | mode_seconds |
|---|---|---|---|---|---|---|---|
| 1 | cherries | 100 | 80 | 75 | 0 | 8 | 7, 20, 7, 20, 5, 20, 5 |
| 2 | strawberry | 300 | 90 | 85 | -1 | 12 | 7, 20, 7, 20, 5 |
| 3 | peach | 500 | 90 | 85 | -2 | 16 | 7, 20, 7, 20, 5 |
| 4 | peach | 500 | 90 | 85 | -3 | 16 | 7, 20, 7, 20, 5 |
| 5 | apple | 700 | 100 | 95 | -4 | 16 | 5, 20, 5, 20, 5 |
| 6 | apple | 700 | 100 | 95 | -1 | 20 | 5, 20, 5, 20, 5 |
| 7 | grapes | 1000 | 100 | 95 | -4 | 20 | 5, 20, 5, 20, 5 |
| 8 | grapes | 1000 | 100 | 95 | -4 | 20 | 5, 20, 5, 20, 5 |
| 9 | galaxian | 2000 | 100 | 95 | -5 | 25 | 5, 20, 5, 20, 5 |
| 10 | galaxian | 2000 | 100 | 95 | -1 | 25 | 5, 20, 5, 20, 5 |
| 11 | bell | 3000 | 100 | 95 | -4 | 25 | 5, 20, 5, 20, 5 |
| 12 | bell | 3000 | 100 | 95 | -5 | 33 | 5, 20, 5, 20, 5 |
| 13 | key | 5000 | 100 | 95 | -5 | 33 | 5, 20, 5, 20, 5 |

**How to read it**
- `mode_seconds`: scatter, chase, scatter, chase... in turns. When the list ends, ghosts chase until the level ends.
- `pacman_speed`, `ghost_speed`: percentage of `full_speed`.
- `edible_change`: seconds added to `edible_duration`. It comes from the arcade times (6s, 5s, 4s...) compared with level 1.
- `elroy_percent`: when this percentage of dots is left, Blinky ignores scatter and gains 5% speed. At half of it, he gains 10%. This is the arcade rule, with its dot counts turned into percentages because your mazes have about 660 dots instead of 244.

**Left out of levels.json**

| Data | Why |
|---|---|
| `dots`, `max_points`, maze, tunnels, ghost house, start positions, split screen | Only true for the original maze |
| `hard_mode`, levels 14 to 256 | Not needed with 13 levels |
| `frames`, `px_per_sec` | The same values in other units |
| 1033s and 1037s chases, then a 1-frame scatter | Longer than your 240s level. "Chase until the end" plays the same |
| `flashes` | Your `FLASH_TIME` of 2s already gives 5 flashes, the arcade number for most levels |
| Slower or faster Pac-Man when eating | You chose one speed |

## Step 2: load the file

- **`src/constants.py`**: add `LEVELS_FILE` (the path, next to the code), `MIN_EDIBLE_TIME = 1.0`, `MAX_HUD_FRUITS = 7` and `FRUIT_SPRITES`. The 8 fruits are already in `pacman_main_sprites.png`, row 3, columns 3 to 10, in the same order as the table above.
- **New `src/level_rules.py`**, with two small functions:
  - `load_level_rules(path)`: reads the JSON and checks that every key exists with the right type. On a problem it prints a clear message and returns `None`.
  - `get_level_rules(rules, level)`: returns the entry for that level, or the last one if the level is higher.
- **`src/__main__.py`**: load the rules after the config, exit cleanly if they are `None`, and call `App(cfg, rules)`.

## Step 3: use the data in `src/gui.py` (class `App`)

Each part can be tested before starting the next one.

1. **Current level:** `next_level()` stores `self.level_rules = get_level_rules(self.rules, self.level)`. `__init__` does the same for level 1, before it calls `respawn()`.
2. **Speeds:** new `set_speeds()`, called in `next_level()`. Pac-Man needs both `speed` and `cur_speed` set, because only ghosts refresh `cur_speed` by themselves.
3. **Mode schedule:** new `start_schedule()` and `next_mode()` replace the fixed 7.0 and 20.0. `respawn()` calls `start_schedule()`, which covers both a new level and a lost life. The timer still stops while ghosts are edible.
4. **Edible time:** `max(MIN_EDIBLE_TIME, edible_duration / 1000 + edible_change)`.
5. **Ghost combo:** new `self.ghosts_eaten`, reset to 0 at each super pac-gum. Points are `points_per_ghost * ghost_combo[self.ghosts_eaten]`.
6. **Elroy:** new `update_elroy()` sets Blinky's speed and his existing, unused `self.elroy`. In `src/ghost.py`, `Blinky.decide_direction` checks `self.elroy` instead of the fixed 10%.
7. **Fruit:** new `update_fruit(dt)`, with `self.fruit_left` (seconds left) and `self.fruits_shown` (0, 1 or 2).
   - It compares the dots eaten with `board.total_gums`, which already exists.
   - Pac-Man eats the fruit when `self.p.location == self.board.entry`.
   - `respawn()` clears the visible fruit. Only `next_level()` resets `fruits_shown`, so dying doesn't bring a fruit back.

## Step 4: draw it (class `Renderer`, also in `src/gui.py`)

- `draw_fruit(name, location)`: uses `get_tile` and `paste_sprite`, like `draw_figures`. It is called before the figures, so Pac-Man appears on top.
- `draw_fruit_history(names)`: right-aligned in the bottom strip, with the current fruit last. Seven icons fit from 13 cells wide. Narrower mazes show as many as fit, so they never cover the LEVEL text.
- `draw_hud`: PAUSED moves to the centre of the screen. READY! is hidden while paused, because both use the same place.

## Step 5: update `README.md`

Add a `levels.json` section, and explain that `edible_duration` and `points_per_ghost` are now base values.

## Small choices I made (tell me if you disagree)

- **Edible time never goes below 1 second.** Config allows 5s, and 5 - 5 would be 0 on level 9.
- **Edible ghosts keep your current rule** of 70% of their normal speed, which is close to the arcade.
- **Eating a fruit shows its points and pauses for 1 second**, reusing what you have for ghosts. The arcade doesn't pause for fruits.
- **Ghosts don't turn around when the mode changes.** The arcade does this, but it is a movement rule and not level data.

## How to test

1. Run `make lint` before and after, and check that there are no new errors.
2. Check `level_rules.py` in the terminal: levels 1, 13 and 14 (14 gives entry 13), a missing file, broken JSON and a missing key.
3. Run `uv run python src src/config.json` and check:
   - Level 1: scatter 7s, then chase 20s. After losing a life, scatter starts again.
   - Cherries appear at 30% and 70% of the dots, give 100 points and disappear after 10s or when Pac-Man dies.
   - Four ghosts in a row give 200, 400, 800 and 1600.
   - SPACE shows PAUSED in the centre.
4. Use a temporary config with 14 levels, and press `n` to skip levels. Check the 8 fruits, the history in the HUD, the speeds and the edible times. Repeat with 10-cell-wide mazes to check the HUD.

## Good to know (not part of this plan)

- `config.json` has 3 levels, so a normal game only shows cherries, strawberry and peach. Add more entries to `levels` there to see the rest.
- `make run` doesn't pass a config file, so it stops with "invalid number of arguments passed".
- `pacman_levels.json` is not used by the game. I won't change or delete it.
