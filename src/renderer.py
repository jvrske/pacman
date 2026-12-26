import pygame
from maze_loader import Board
from player import Player
from ghost import Ghost


def run_game(cfg: dict) -> None:
    pygame.init()
    CELL_SIZE = 32
    COOLDOWN_MS = 300

    board = Board(width=cfg["width"], height=cfg["height"], seed=cfg["seed"])
    width_px = len(board.maze_gen.maze[0]) * CELL_SIZE
    height_px = len(board.maze_gen.maze) * CELL_SIZE
    screen = pygame.display.set_mode((width_px, height_px))
    clock = pygame.time.Clock()
    running = True
    p = Player("Caio", board.entry, board, cfg["lives"])
    ghosts = [
        Ghost((0, 0), board),
        Ghost((board.width - 1, 0), board),
        Ghost((0, board.height - 1), board),
        Ghost((board.width - 1, board.height - 1), board)
    ]
    score = 0
    font = pygame.font.Font(None, 36)
    last_ghost_move = 0
    edible_until = 0
    game_won = False
    invencible = False
    freeze_ghosts = False

    while running:
        clock.tick(60)
        screen.fill((0, 0, 0))
        if p.lives < 1:
            running = False
        if len(board.pacgums) == 0:
            game_won = True
            running = False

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

        # posicionamento das pacgums
        for (x, y) in board.pacgums:
            cx = x * CELL_SIZE + CELL_SIZE // 2
            cy = y * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(screen, (255, 255, 255), (cx, cy), 3)

        # posicionamento das super pacgums
        for (x, y) in board.superpacgum:
            cx = x * CELL_SIZE + CELL_SIZE // 2
            cy = y * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(screen, (255, 255, 255), (cx, cy), 8)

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
        text_surface = font.render(f"Score: {score}", True, (255, 255, 255))
        screen.blit(text_surface, (10, 10))

        # movimento dos ghosts
        if not freeze_ghosts:
            now = pygame.time.get_ticks()
            if now - last_ghost_move >= COOLDOWN_MS:
                for ghost in ghosts:
                    ghost.move(ghost.decide_direction(p.location, board), board)
                    last_ghost_move = now
        pygame.display.flip()

        # movimentacao do player
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    p.move("N", board)
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        edible_until = (
                            pygame.time.get_ticks() + cfg["edible_duration"]
                        )
                        for ghost in ghosts:
                            ghost.edible = True
                        score += cfg["points_per_super_pacgum"]
                if event.key == pygame.K_d:
                    p.move("E", board)
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        edible_until = (
                            pygame.time.get_ticks() + cfg["edible_duration"]
                        )
                        for ghost in ghosts:
                            ghost.edible = True
                        score += cfg["points_per_super_pacgum"]
                if event.key == pygame.K_s:
                    p.move("S", board)
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        edible_until = (
                            pygame.time.get_ticks() + cfg["edible_duration"]
                        )
                        for ghost in ghosts:
                            ghost.edible = True
                        score += cfg["points_per_super_pacgum"]
                if event.key == pygame.K_a:
                    p.move("W", board)
                    eat = board.eat(p.location)
                    if eat == 1:
                        score += cfg["points_per_pacgum"]
                    elif eat == 2:
                        edible_until = (
                            pygame.time.get_ticks() + cfg["edible_duration"]
                        )
                        for ghost in ghosts:
                            ghost.edible = True
                        score += cfg["points_per_super_pacgum"]

                # ativacao cheat mode
                if event.key == pygame.K_F1:
                    if not invencible:
                        invencible = True
                    else:
                        invencible = False
                if event.key == pygame.K_F2:
                    if not freeze_ghosts:
                        freeze_ghosts = True
                    else:
                        freeze_ghosts = False
                if event.key == pygame.K_F3:
                    pass

        # checar se o ghost ainda tem que estar edible
        if pygame.time.get_ticks() >= edible_until:
            for ghost in ghosts:
                ghost.edible = False

        # checar se algum ghost colidiu com o player e checar a
        # situacao atual do ghost
        for ghost in ghosts:
            if p.location == ghost.location:
                if not ghost.edible:
                    if not invencible:
                        p.lives -= 1
                        p.respawn()
                else:
                    score += cfg["points_per_ghost"]
                    ghost.respawn()
    pygame.quit()
    if game_won:
        print(f"You Win! Final score: {score}")
    else:
        print(f"Game over. Final score: {score}")
