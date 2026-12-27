import sys
import time
from enum import Enum, auto
from pathlib import Path

from mlx import Mlx
from mazegenerator import MazeGenerator
from maze_cell import cell_pieces
from figures import FIGURES
from maze_loader import Board
from player import Player
from ghost import Ghost
from entity import Entity
from constants import (
    BLUE, CELL_PX, CELL_TILES, DEATH_DURATION, DEATH_FRAMES, DOT, E, FILLED,
    GHOST_TILES, KEY_DOWN, KEY_ESC, KEY_LEFT, KEY_PALETTE, KEY_RIGHT, KEY_UP,
    KEY_SPACE, MAZE_CELL_PX, MAZE_SHEET_FILE, MAZE_SHEET_TILE_AND_GAP,
    MAZE_SHEET_X0, MAZE_SIZE, MAZE_TILE_SIZE, N, POWER, POWER_TILES, S, SCALE,
    SPRITE_SHEET_FILE, SPRITE_SHEET_X0, SPRITE_SIZE, W, WHITE, KEY_ARROW, KEY_ARROW_DIR
)


class Phase(Enum):
    PLAYING = auto()
    DYING = auto()


class Image:
    def __init__(self, m: Mlx, mlx_ptr: int, ptr: int,
                 width: int, height: int) -> None:

        self.m, self.mlx, self.ptr = m, mlx_ptr, ptr
        self.width, self.height = width, height

        self.pixels, self.bpp, self.size_line, self.fmt = (
            m.mlx_get_data_addr(ptr)
        )
        self.alpha_idx = 3 if self.fmt == 0 else 0

    @classmethod
    def new(cls, m: Mlx, mlx_ptr: int, width: int, height: int) -> 'Image':
        ptr = m.mlx_new_image(mlx_ptr, width, height)
        if ptr is None:
            raise RuntimeError("failed to create image")
        return cls(m, mlx_ptr, ptr, width, height)

    @classmethod
    def load_png(cls, m: Mlx, mlx_ptr: int, path: Path) -> 'Image':
        ptr, w, h = m.mlx_png_file_to_image(mlx_ptr, str(path))
        if ptr is None:
            raise RuntimeError(f"failed to load png at {path}")
        return cls(m, mlx_ptr, ptr, w, h)

    def destroy(self) -> None:
        self.m.mlx_destroy_image(self.mlx, self.ptr)


def bytes_to_rgb(color_bytes: memoryview, fmt: int) -> tuple[int, int, int]:
    b1 = color_bytes[0]
    b2 = color_bytes[1]
    b3 = color_bytes[2]
    b4 = color_bytes[3]

    return (b3, b2, b1) if fmt == 0 else (b2, b3, b4)


def paste(dst: Image, rows: list[bytes], x: int, y: int) -> None:
    """Copy a cut tile into dst, with its top-left pixel at (x, y)."""
    for r, data in enumerate(rows):
        d = (y + r) * dst.size_line + x * 4
        dst.pixels[d: d + len(data)] = data


def paste_sprite(dst: Image, rows: list[bytes], x: int, y: int) -> None:
    """Like paste(), but black pixels are transparent."""
    for r, data in enumerate(rows):
        d = (y + r) * dst.size_line + x * 4
        for i in range(0, len(data), 4):
            if data[i:i + 3] != b"\x00\x00\x00":
                dst.pixels[d + i:d + i + 4] = data[i:i + 4]


class Animation:
    """Play a sequence of sprites once, driven by elapsed time."""

    def __init__(self, frame_count: int, frame_duration: float) -> None:
        self.frame_count = frame_count
        self.frame_duration = frame_duration  # seconds per sprite
        self.elapsed = 0.0

    def reset(self) -> None:
        self.elapsed = 0.0

    def update(self, dt: float) -> None:
        self.elapsed += dt

    @property
    def done(self) -> bool:
        return self.elapsed >= self.frame_count * self.frame_duration

    @property
    def index(self) -> int:
        return min(int(self.elapsed / self.frame_duration),
                   self.frame_count - 1)


class World:
    def __init__(self) -> None:
        self.mazegen = MazeGenerator(MAZE_SIZE, False)
        self.maze = self.mazegen.maze
        print(self.maze)
        center_x, center_y = MAZE_SIZE[0] // 2 - 1, MAZE_SIZE[1] // 2 - 1
        pinky_x, pinky_y = center_x, center_y + 2
        self.figures: dict[str, tuple[int, int]] = {
            "pac": (center_x, center_y),
            "pinky": (pinky_x, pinky_y)
        }
        self.dots: dict[tuple[int, int], str] = self.make_dots()
        px, py = self.figures["pac"]
        self.dots.pop((px * CELL_TILES + 1, py * CELL_TILES + 1))
        self.phase = Phase.PLAYING
        self.death = Animation(DEATH_FRAMES, DEATH_DURATION / DEATH_FRAMES)

    def make_dots(self) -> dict[tuple[int, int], str]:
        """Pac dot on center and every corridor tile"""
        dots: dict[tuple[int, int], str] = {}
        for y, line in enumerate(self.maze):
            for x, cell in enumerate(line):
                if cell == N | E | S | W:
                    continue
                cx, cy = x * CELL_TILES + 1, y * CELL_TILES + 1
                dots[(cx, cy)] = "power" if (x, y) in POWER_TILES else "dot"
                for wall, (dx, dy) in ((N, (0, -1)), (E, (1, 0)), (S, (0, 1)), (W, (-1, 0))):
                    if not cell & wall:
                        dots[(cx + dx, cy + dy)] = "dot"
        return dots

    def kill_pac(self) -> None:
        if self.phase is Phase.PLAYING:
            self.phase = Phase.DYING
            self.death.reset()

    def respawn(self) -> None:
        self.mazegen.generate()

    def update(self, dt: float) -> None:
        if self.phase is Phase.DYING:
            self.death.update(dt)
            if self.death.done:
                self.respawn()
                self.phase = Phase.PLAYING
            return


class TileSheet:
    def __init__(self, maze_sheet: Image, sprite_sheet: Image) -> None:
        self.m_sheet = maze_sheet
        self.s_sheet = sprite_sheet
        self.maze_cache: dict[tuple[int, int], list[bytes]] = {}
        self.sprite_cache: dict[tuple[int, int], list[bytes]] = {}

    def get_tile(self, row: int, col: int, sheet: int) -> list[bytes]:
        if sheet == 1:
            return self._sprite_tile(row, col)
        return self._maze_tile(row, col)

    def _maze_tile(self, row: int, col: int) -> list[bytes]:
        if (row, col) not in self.maze_cache:
            self.maze_cache[(row, col)] = self.cut_maze_tile(row, col)
        return self.maze_cache[(row, col)]

    def cut_maze_tile(self, row: int, col: int) -> list[bytes]:
        sheet_x = MAZE_SHEET_X0 + col * MAZE_SHEET_TILE_AND_GAP   # top-left pixel
        sheet_y = row * MAZE_SHEET_TILE_AND_GAP
        rows: list[bytes] = []
        for r in range(MAZE_TILE_SIZE):
            s = (sheet_y + r) * self.m_sheet.size_line + sheet_x * 4
            src = bytes(self.m_sheet.pixels[s:s + MAZE_TILE_SIZE * 4])
            # widen: repeat every 4-byte pixel SCALE times ...
            wide = b"".join(src[i:i + 4] * SCALE for i in range(0, MAZE_TILE_SIZE * 4, 4))
            rows.extend([wide] * SCALE)         # ... and every row too
        return rows

    def _sprite_tile(self, row: int, col: int) -> list[bytes]:
        if (row, col) not in self.sprite_cache:
            self.sprite_cache[(row, col)] = self.cut_sprite_tile(row, col)
        return self.sprite_cache[(row, col)]

    def cut_sprite_tile(self, row: int, col: int) -> list[bytes]:
        sheet_x = SPRITE_SHEET_X0 + col * SPRITE_SIZE
        sheet_y = row * SPRITE_SIZE
        rows: list[bytes] = []
        for r in range(SPRITE_SIZE):
            s = (sheet_y + r) * self.s_sheet.size_line + sheet_x * 4
            src = bytes(self.s_sheet.pixels[s:s + SPRITE_SIZE * 4])
            wide = b"".join(src[i:i + 4] * SCALE for i in range(0, SPRITE_SIZE * 4, 4))
            rows.extend([wide] * SCALE)
        return rows


class Renderer:
    def __init__(self, m: Mlx, mlx_ptr: int, maze_size: tuple[int, int]) -> None:
        self.maze_sheet = Image.load_png(m, mlx_ptr, MAZE_SHEET_FILE)
        self.sprite_sheet = Image.load_png(m, mlx_ptr, SPRITE_SHEET_FILE)
        self.tiles = TileSheet(self.maze_sheet, self.sprite_sheet)
        self.screen = Image.new(m, mlx_ptr, maze_size[0], maze_size[1])
        self.palette = BLUE
        self.background: dict[int, bytes] = {}

    def build(self, board: Board) -> None:
        start = time.monotonic()
        for palette in FILLED, BLUE, WHITE:
            self.background[palette] = self.make_palette(board, palette)
        print(f"maze backgrounds created in {time.monotonic() - start:.3f} s")

    def make_palette(self, board: Board, palette: int) -> bytes:
        """Paste the 3x3 tiles of every maze cell, then keep a copy."""
        for y, line in enumerate(board.maze_gen.maze):
            for x, cell in enumerate(line):
                pieces = cell_pieces(cell, x, y)
                for ty in range(CELL_TILES):
                    for tx in range(CELL_TILES):
                        row, col = pieces[ty][tx]
                        tile = self.tiles.get_tile(row + palette, col, sheet=0)
                        paste(self.screen, tile, (x * CELL_TILES + tx) * CELL_PX, (y * CELL_TILES + ty) * CELL_PX)
        return bytes(self.screen.pixels)

    def draw_pac_dots(self, board: Board) -> None:
        for tx, ty in board.pacgums:
            row, col = DOT
            tile = self.tiles.get_tile(row + self.palette, col, sheet=0)
            paste(self.screen, tile, tx * CELL_PX, ty * CELL_PX)

    def draw_super_pac_dots(self, board: Board) -> None:
        for tx, ty in board.superpacgum:
            row, col = POWER
            tile = self.tiles.get_tile(row + self.palette, col, sheet=0)
            paste(self.screen, tile, tx * CELL_PX, ty * CELL_PX)

    def draw_figures(self, entities: list[Entity]) -> None:
        # dying = board.phase is Phase.DYING
        offset = (CELL_PX - SPRITE_SIZE * SCALE) // 2
        for e in entities:
            cx, cy = e.position
            # if (dying and k == "pac"):
            #     r, c = FIGURES["pac"]["dead"][board.death.index]
            # else:
            r, c = e.sprite()
            tile = self.tiles.get_tile(r, c, sheet=1)
            paste_sprite(self.screen, tile,
                         round(cx * CELL_PX) + offset,
                         round(cy * CELL_PX) + offset)


PAC_DEATH_TIME: float = 2
FRAME_TIME = 1 / 60
MAX_DT = 0.05


class App:
    def __init__(self, cfg: dict) -> None:
        self.cfg = cfg
        self.board = Board(width=cfg["width"], height=cfg["height"],
                           seed=cfg["seed"])
        # self.world = World()
        self.m = Mlx()
        self.mlx = self.m.mlx_init()
        if self.mlx is None:
            sys.exit("mlx_init() failed")
        self.maze_size: tuple[int, int] = (cfg["width"] * MAZE_CELL_PX,
                                           cfg["height"] * MAZE_CELL_PX)
        self.win = self.m.mlx_new_window(self.mlx, self.maze_size[0],
                                         self.maze_size[1], "PacMan")
        if self.win is None:
            sys.exit("mlx_new_window() failed")
        self.view = Renderer(self.m, self.mlx, self.maze_size)
        self.view.build(self.board)

        self.p = Player("New Player", self.board.entry, cfg["lives"])
        self.ghosts = [
            Ghost("blinky", GHOST_TILES[0]),
            Ghost("pinky", GHOST_TILES[1]),
            Ghost("inky", GHOST_TILES[2]),
            Ghost("clyde", GHOST_TILES[3])
        ]
        self.entities: list[Entity] = []
        self.entities.append(self.p)
        self.entities.extend(self.ghosts)
        self.score = 0
        self.edible_left: float = 0.0   # seconds ghosts stay edible
        self.game_won = False
        self.invencible = False
        self.freeze_ghosts = False
        self.pressed: set[int] = set()
        self.last_arrow_pressed = KEY_LEFT
        self.last_time = time.monotonic()
        self.running = True   # ainda necessário?
        self.paused = False
        self.fps: float = 0.0

    def palette(self, palette: int) -> None:
        self.view.palette = palette

    def on_press(self, keycode: int, _param: object) -> None:
        if keycode == KEY_ESC:
            self.m.mlx_loop_exit(self.mlx)
        # elif keycode == ord("d"):
            # self.world.kill_pac()
        elif keycode == KEY_SPACE:
            self.paused = not self.paused
            self.running = not self.paused
        elif keycode in KEY_ARROW:
            self.last_arrow_pressed = keycode
        elif keycode in KEY_PALETTE:
            self.palette(KEY_PALETTE[keycode])
        self.pressed.add(keycode)

    def on_release(self, keycode: int, _param: object) -> None:
        self.pressed.discard(keycode)

    def on_close(self, _param: object) -> None:
        self.m.mlx_loop_exit(self.mlx)

    def frame(self, _param: object) -> None:
        now = time.monotonic()
        dt = min((now - self.last_time), MAX_DT)
        self.last_time = now
        if self.running:
            self.update(dt)
        screen = self.view.screen
        self.m.mlx_sync(self.mlx, self.m.SYNC_IMAGE_WRITABLE, screen.ptr)
        screen.pixels[:] = self.view.background[self.view.palette]
        self.view.draw_pac_dots(self.board)
        self.view.draw_super_pac_dots(self.board)
        self.view.draw_figures(self.entities)
        # self.view.draw_hud()

        status = "PAUSED" if self.paused else ""
        self.m.mlx_string_put(self.mlx, self.win, 10, 20, 0xFFFFFF00,
                              f"FPS {self.fps:5.1f}  {status}")
        self.m.mlx_put_image_to_window(self.mlx, self.win, screen.ptr, 0, 0)
        time.sleep(max(0.0, FRAME_TIME - (time.monotonic() - now)))

    def update(self, dt: float) -> None:
        b = self.board
        if self.p.lives < 1:
            self.running = False
            return
        if len(b.pacgums) == 0 and len(b.superpacgum) == 0:
            self.game_won = True
            self.running = False
            return
        # ------- player movement -------
        new_dir = KEY_ARROW_DIR[self.last_arrow_pressed]
        if self.p.can_move(new_dir, b):
            self.p.move(new_dir, b)
        else:
            self.p.move(self.p.last_direction, b)
        # dx = (KEY_RIGHT in self.pressed) - (KEY_LEFT in self.pressed)
        # dy = (KEY_DOWN in self.pressed) - (KEY_UP in self.pressed)
        # if dy == -1:
        #     self.p.move("N", b)
        # elif dx == 1:
        #     self.p.move("E", b)
        # elif dy == 1:
        #     self.p.move("S", b)
        # elif dx == -1:
        #     self.p.move("W", b)
        self.p.update(dt)
        eat = self.board.eat(self.p.location)
        if eat == 1:
            self.score += self.cfg["points_per_pacgum"]
        elif eat == 2:
            self.edible_left = self.cfg["edible_duration"] / 1000
            for ghost in self.ghosts:
                ghost.edible = True
            self.score += self.cfg["points_per_super_pacgum"]
        if not self.freeze_ghosts:
            for ghost in self.ghosts:
                if ghost.direction is None:     # only decide when on a tile
                    ghost.move(ghost.decide_direction(self.p.location, b), b)
                ghost.update(dt)
        self.edible_left = max(0.0, self.edible_left - dt)
        if self.edible_left == 0:
            for ghost in self.ghosts:
                ghost.edible = False
        for ghost in self.ghosts:
            px, py = self.p.position
            gx, gy = ghost.position
            if abs(px - gx) + abs(py - gy) < 0.5:
                if not ghost.edible:
                    if not self.invencible:
                        self.p.lives -= 1
                        self.p.respawn()
                else:
                    self.score += self.cfg["points_per_ghost"]
                    ghost.respawn()

    def run(self) -> int:
        self.palette(BLUE)
        self.m.mlx_do_key_autorepeatoff(self.mlx)
        self.m.mlx_hook(self.win, 2, 1, self.on_press, None)
        self.m.mlx_hook(self.win, 3, 2, self.on_release, None)
        self.m.mlx_hook(self.win, 33, 0, self.on_close, None)
        self.m.mlx_loop_hook(self.mlx, self.frame, None)
        self.m.mlx_loop(self.mlx)
        self.m.mlx_do_key_autorepeaton(self.mlx)
        for img in (self.view.maze_sheet, self.view.sprite_sheet,
                    self.view.screen):
            img.destroy()
        self.m.mlx_destroy_window(self.mlx, self.win)
        self.m.mlx_release(self.mlx)
        return 0


if __name__ == "__main__":
    App().run()
