
N, E, S, W = 1, 2, 4, 8              # the wall bits of MazeGenerator

# One maze cell = a block of 3x3 tiles:
#
#     NW  N  NE      center: always corridor (a dot)
#      W  .  E       sides:  a wall line if closed, a dot if open
#     SW  S  SE      corners: always wall
#

BLANK: tuple[int, int] = (2, 12)     # all black

# The side tile: straight line, corridor to the center.
SIDE: dict[int, tuple[int, int]] = {
    N: (1, 4),       # horizontal line, corridor below
    S: (0, 14),      # horizontal line, corridor above
    W: (1, 8),       # vertical line, corridor on the right
    E: (1, 9),       # vertical line, corridor on the left
}

# Corner tile depends on the 2 walls of the cell that touch it:
#  both walls = inner corner: line curves around the corridor
#  one wall = continue that line
#  no wall = outer corner: line curves outward
Corner = dict[tuple[bool, bool], tuple[int, int]]
CORNER_NW: Corner = {(True, True): (2, 2),
                     (True, False): SIDE[N],
                     (False, True): SIDE[W],
                     (False, False): (1, 10)}
CORNER_NE: Corner = {(True, True): (2, 3),
                     (True, False): SIDE[N],
                     (False, True): SIDE[E],
                     (False, False): (1, 11)}
CORNER_SW: Corner = {(True, True): (2, 4),
                     (True, False): SIDE[S],
                     (False, True): SIDE[W],
                     (False, False): (1, 6)}
CORNER_SE: Corner = {(True, True): (2, 5),
                     (True, False): SIDE[S],
                     (False, True): SIDE[E],
                     (False, False): (1, 7)}


def cell_pieces(cell: int, x: int, y: int) -> list[list[tuple[int, int]]]:

    """The 3x3 tiles of one maze cell, chosen from its own 4 wall bits."""

    if cell == N | E | S | W:            # a cell of the '42': all black
        return [[BLANK, BLANK, BLANK]] * 3

    n, e, s, w = bool(cell & N), bool(cell & E), bool(cell & S), bool(cell & W)

    def side(wall: int) -> tuple[int, int]:
        return SIDE[wall] if cell & wall else BLANK

    # def center(x: int, y: int) -> tuple[int, int]:
    #     if (x, y) in POWER_TILES:
    #         return POWER
    #     return DOT

    return [
        [CORNER_NW[n, w], side(N), CORNER_NE[n, e]],
        [side(W), BLANK, side(E)],
        [CORNER_SW[s, w], side(S), CORNER_SE[s, e]],
    ]
