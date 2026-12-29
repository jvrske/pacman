# Pac-Man

## Running the game

```sh
uv run python src src/config.json
```

## Configuration

The game takes one argument: the path to a `.json` configuration file.

The file is standard JSON, plus comments: any line starting with `#` or `//` is
ignored. A comment must be on its own line, not after a value.

| Key | Type | Default | Minimum | Description |
|---|---|---|---|---|
| `highscore_filename` | string | `"highscores.json"` | | File for the high scores (not used by the game yet) |
| `levels` | array | 3 levels of 14 x 15 | 1 level | The levels, in the order they are played |
| `lives` | integer | 3 | 1 | Lives at the start of the game |
| `pacgum` | integer | 42 | 1 | Number of pac-gums (not used by the game yet: every corridor is filled) |
| `points_per_pacgum` | integer | 10 | 5 | Points for eating a pac-gum |
| `points_per_super_pacgum` | integer | 50 | 25 | Points for eating a super pac-gum |
| `points_per_ghost` | integer | 200 | 100 | Points for eating a ghost |
| `seed` | integer | 42 | 1 | Maze seed of level 1; each later level adds 1 |
| `level_max_time` | integer | 240 | 30 | Time limit of each level, in seconds |
| `edible_duration` | integer | 8000 | 5000 | How long ghosts stay edible, in milliseconds |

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
