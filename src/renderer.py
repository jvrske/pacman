import pygame
from maze_loader import Board
from player import Player


CELL_SIZE = 32
pygame.init()

board = Board(width=30, height=28, seed=42)
width_px = len(board.maze_gen.maze[0]) * CELL_SIZE
height_px = len(board.maze_gen.maze) * CELL_SIZE
screen = pygame.display.set_mode((width_px, height_px))
clock = pygame.time.Clock()
running = True
p = Player("Caio", board.entry, board)

while running:
    clock.tick(60)
    screen.fill((0, 0, 0))

    for y, row in enumerate(board.maze_gen.maze):
        for x, _ in enumerate(row):
            px, py = x * CELL_SIZE, y * CELL_SIZE
            if board.has_walls(x, y, "N"):
                pygame.draw.line(screen, (255, 255, 255), (px, py),
                                 (px + CELL_SIZE, py))
            if board.has_walls(x, y, "E"):
                pygame.draw.line(screen, (255, 255, 255), (px + CELL_SIZE, py),
                                 (px + CELL_SIZE, py + CELL_SIZE))
            if board.has_walls(x, y, "S"):
                pygame.draw.line(screen, (255, 255, 255),
                                 (px + CELL_SIZE, py + CELL_SIZE),
                                 (px, py + CELL_SIZE))
            if board.has_walls(x, y, "W"):
                pygame.draw.line(screen, (255, 255, 255), (px, py + CELL_SIZE),
                                 (px + CELL_SIZE, py))

    player_px = p.location[0] * CELL_SIZE + CELL_SIZE // 2
    player_py = p.location[1] * CELL_SIZE + CELL_SIZE // 2
    pygame.draw.circle(screen, (255, 255, 0), (player_px, player_py),
                       CELL_SIZE // 2 - 2)
    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w:
                p.move("N")
            if event.key == pygame.K_d:
                p.move("E")
            if event.key == pygame.K_s:
                p.move("S")
            if event.key == pygame.K_a:
                p.move("W")

pygame.quit()
