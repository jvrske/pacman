import pygame
from maze_loader import Board
from player import Player
from ghost import Ghost
import time


def run_game(cfg: dict) -> None:
    CELL_SIZE = 32
    COOLDOWN_MS = 300
    pygame.init()

    start = pygame.time.get_ticks()
    board = Board(width=cfg["width"], height=cfg["height"], seed=cfg["seed"])
    width_px = len(board.maze_gen.maze[0]) * CELL_SIZE
    height_px = len(board.maze_gen.maze) * CELL_SIZE
    screen = pygame.display.set_mode((width_px, height_px))
    clock = pygame.time.Clock()
    running = True
    p = Player("Caio", board.entry, board)
    ghosts = [
        Ghost((0, 0), board),
        Ghost((board.width - 1, 0), board),
        Ghost((0, board.height - 1), board),
        Ghost((board.width - 1, board.height - 1), board)
    ]
    score = 0
    font = pygame.font.Font(None, 36)
    text_surface = font.render(f"Score: {score}", True, (255, 255, 255))
    last_ghost_move = 0

    while running:
        clock.tick(60)
        screen.fill((0, 0, 0))
        # desenho do board
        for y, row in enumerate(board.maze_gen.maze):
            for x, _ in enumerate(row):
                px, py = x * CELL_SIZE, y * CELL_SIZE
                if board.has_walls(x, y, "N"):
                    pygame.draw.line(screen, (255, 255, 255), (px, py),
                                     (px + CELL_SIZE, py))
                if board.has_walls(x, y, "E"):
                    pygame.draw.line(screen, (255, 255, 255),
                                     (px + CELL_SIZE, py),
                                     (px + CELL_SIZE, py + CELL_SIZE))
                if board.has_walls(x, y, "S"):
                    pygame.draw.line(screen, (255, 255, 255),
                                     (px + CELL_SIZE, py + CELL_SIZE),
                                     (px, py + CELL_SIZE))
                if board.has_walls(x, y, "W"):
                    pygame.draw.line(screen, (255, 255, 255),
                                     (px, py + CELL_SIZE),
                                     (px + CELL_SIZE, py))
        # posicionamento do player no board
        player_px = p.location[0] * CELL_SIZE + CELL_SIZE // 2
        player_py = p.location[1] * CELL_SIZE + CELL_SIZE // 2
        pygame.draw.circle(screen, (255, 255, 0), (player_px, player_py),
                           CELL_SIZE // 2 - 2)
        # posicionamento dos ghosts no board
        for ghost in ghosts:
            ghost_px = ghost.location[0] * CELL_SIZE + CELL_SIZE // 2
            ghost_py = ghost.location[1] * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(screen, (255, 0, 0), (ghost_px, ghost_py),
                               CELL_SIZE // 2 - 2)
        # mostrador do score
        screen.blit(text_surface, (10, 10))
        now = pygame.time.get_ticks()
        if now - last_ghost_move >= COOLDOWN_MS:
            for ghost in ghosts:
                ghost.move(ghost.decide_direction(p.location))
                last_ghost_move = now
        pygame.display.flip()

        # movimentacao do player
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    p.move("N")
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        score += cfg["points_per_super_pacgum"]
                if event.key == pygame.K_d:
                    p.move("E")
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        score += cfg["points_per_super_pacgum"]
                if event.key == pygame.K_s:
                    p.move("S")
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        score += cfg["points_per_super_pacgum"]
                if event.key == pygame.K_a:
                    p.move("W")
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        score += cfg["points_per_super_pacgum"]

    pygame.quit()
