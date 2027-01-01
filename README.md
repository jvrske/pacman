# Pac-Man

## Running the game

```sh
uv run python src config.json
```

## Configuration (`config.json`)

The game takes one argument: the path to a `.json` configuration file.

The file is standard JSON, plus comments: any line starting with `#` or `//` is
ignored. A comment must be on its own line, not after a value.

| Key | Type | Default | Minimum | Description |
|---|---|---|---|---|
| `highscore_filename` | string | `"highscores.json"` | | File for the high scores, inside the `highscores/` folder |
| `levels` | array | 10 levels of 14 x 15 | 1 level | The levels, in the order they are played |
| `lives` | integer | 3 | 1 | Lives at the start of the game |
| `pacgum` | integer | 42 | 1 | Number of pac-gums (not used by the game yet: every corridor is filled) |
| `points_per_pacgum` | integer | 10 | 5 | Points for eating a pac-gum |
| `points_per_super_pacgum` | integer | 50 | 25 | Points for eating a super pac-gum |
| `points_per_ghost` | integer | 200 | 100 | Base points for eating a ghost, multiplied by [`ghost_combo`](#level-rules-srclevelsjson) |
| `seed` | integer | 42 | 1 | Maze seed of level 1; each later level adds 1 |
| `level_max_time` | integer | 240 | 30 | Time limit of each level, in seconds |
| `edible_duration` | integer | 8000 | 5000 | Base time ghosts stay edible, in milliseconds. Each level changes it with [`edible_change`](#level-rules-srclevelsjson) |

Each item in `levels` is an object:

| Key | Type | Default | Minimum | Description |
|---|---|---|---|---|
| `width` | integer | 14 | 10 | Maze width, in cells |
| `height` | integer | 15 | 10 | Maze height, in cells |

Example:

```
# a short game
{
    "levels": [
        {"width": 14, "height": 15},
        {"width": 16, "height": 15}
    ],
    "lives": 5
}
```

### Invalid values

- A missing key uses its default.
- A value of the wrong type or below the minimum is replaced by its default,
  with a message in the terminal.
- If the file is not valid JSON, every setting uses its default.
- If the file does not exist, the game prints an error and exits.

## Level rules (`src/levels.json`)

`config.json` sets the mazes and the base values. `src/levels.json` sets how the
difficulty changes from level to level, based on the original arcade game.

It is part of the game, not an argument. It is standard JSON without comments,
and it has no default values: every key below is required. If the file is
missing or is not valid JSON, the game prints an error and exits.

These keys apply to every level:

| Key | Value | Description |
|---|---|---|
| `full_speed` | 9.5 | Speed that counts as 100%, in tiles per second (a maze cell is 3 x 3 tiles) |
| `fruit_triggers` | [30, 70] | Percentages of dots eaten that make a fruit appear |
| `fruit_seconds` | 10 | How long a fruit stays on the maze, in seconds |
| `ghost_combo` | [1, 2, 4, 8] | Multipliers for the 1st, 2nd, 3rd and 4th ghost eaten with the same super pac-gum |
| `elroy_boost` | 5 | Speed Blinky gains when few dots are left, in percentage points |
| `levels` | 13 levels | The rules of each level, in order |

Each item in `levels` is an object:

| Key | Level 1 | Description |
|---|---|---|
| `level` | 1 | Level number, only to make the file easier to read |
| `fruit` | `"cherries"` | `cherries`, `strawberry`, `peach`, `apple`, `grapes`, `galaxian`, `bell` or `key` |
| `fruit_points` | 100 | Points for eating the fruit |
| `pacman_speed` | 80 | Pac-Man's speed, as a percentage of `full_speed` |
| `ghost_speed` | 75 | Speed of the ghosts, as a percentage of `full_speed` |
| `edible_change` | 0 | Seconds added to `edible_duration` (negative = shorter) |
| `elroy_percent` | 8 | Percentage of dots left that makes Blinky faster |
| `mode_seconds` | [7, 20, 7, 20, 5, 20, 5] | Seconds of scatter, chase, scatter, chase... in turns |

The number of levels in a game comes from `config.json`. From level 14 on, the
rules of level 13 are used.

### How the rules work

- **Edible time:** `edible_duration / 1000 + edible_change` seconds, and never
  less than 1. With the default 8000, level 1 lasts 8 seconds and level 2 lasts
  7 seconds.
- **Ghost points:** `points_per_ghost` x `ghost_combo`. With the default 200,
  four ghosts in a row give 200, 400, 800 and 1600 points. The combo restarts
  with each super pac-gum.
- **Scatter and chase:** in scatter, each ghost goes to its own corner. In
  chase, they follow Pac-Man. After the last value of `mode_seconds`, they chase
  until the level ends. The timer stops while ghosts are edible, and restarts
  when Pac-Man loses a life.
- **Elroy:** when `elroy_percent` of the dots are left, Blinky gains
  `elroy_boost` speed and ignores scatter. At half of that percentage, he gains
  twice the boost.
- **Fruit:** it appears on Pac-Man's start tile, up to twice per level. It
  disappears if Pac-Man loses a life. The bottom right corner shows the fruits
  of the last levels reached, 7 at most.
