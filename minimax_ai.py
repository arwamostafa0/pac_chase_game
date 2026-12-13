import random
from settings import MINIMAX_DEPTH


def minimax(maze, ghost, player, depth, alpha, beta, ghost_turn):
    # Stop 1: ghost caught the player (sooner capture = higher score)
    if ghost == player:
        return 1000 + depth

    # Stop 2: reached the search depth limit (smaller distance = better for ghost)
    if depth == 0:
        distance = maze.dist[ghost][player]
        return -distance

    # MAX turn: Ghost wants the HIGHEST score
    if ghost_turn:
        best_score = -1000000
        neighbors = maze.neighbors(ghost)

        for next_cell in neighbors:
            score = minimax(maze, next_cell, player, depth - 1, alpha, beta, False)

            if score > best_score:
                best_score = score

            if best_score > alpha:
                alpha = best_score

            if beta <= alpha:
                break

        return best_score

    # MIN turn: Player wants the LOWEST score
    else:
        best_score = 1000000
        neighbors = maze.neighbors(player)

        for next_cell in neighbors:
            score = minimax(maze, ghost, next_cell, depth - 1, alpha, beta, True)

            if score < best_score:
                best_score = score

            if best_score < beta:
                beta = best_score

            if beta <= alpha:
                break

        return best_score


def minimax_move(maze, ghost_pos, player_pos, depth=MINIMAX_DEPTH):
    best_score = -1000000
    best_moves = []
    neighbors = maze.neighbors(ghost_pos)

    for next_cell in neighbors:
        score = minimax(maze, next_cell, player_pos, depth - 1, -1000000, 1000000, False)

        if score > best_score:
            best_score = score
            best_moves = [next_cell]
        elif score == best_score:
            best_moves.append(next_cell)

    return random.choice(best_moves)