"""
Classic Bingo Game - Backend Engine for GUI
Keeps terminal_game.py untouched as a standalone reference.
"""

import random

ORIGINAL_WPATTERNS = [
    # ROW PATTERNS (5)
    [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
    [(1, 0), (1, 1), (1, 2), (1, 3), (1, 4)],
    [(2, 0), (2, 1), (2, 2), (2, 3), (2, 4)],
    [(3, 0), (3, 1), (3, 2), (3, 3), (3, 4)],
    [(4, 0), (4, 1), (4, 2), (4, 3), (4, 4)],
    # COLUMN PATTERNS (5)
    [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],
    [(0, 1), (1, 1), (2, 1), (3, 1), (4, 1)],
    [(0, 2), (1, 2), (2, 2), (3, 2), (4, 2)],
    [(0, 3), (1, 3), (2, 3), (3, 3), (4, 3)],
    [(0, 4), (1, 4), (2, 4), (3, 4), (4, 4)],
    # DIAGONAL PATTERNS (2)
    [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)],
    [(0, 4), (1, 3), (2, 2), (3, 1), (4, 0)],
]

player1_arena = []
player2_arena = []
player1_marked = [[False] * 5 for _ in range(5)]
player2_marked = [[False] * 5 for _ in range(5)]
player1_wpatterns = [list(p) for p in ORIGINAL_WPATTERNS]
player2_wpatterns = [list(p) for p in ORIGINAL_WPATTERNS]
overall_marked = []

number_count = 0
count1 = 0
count2 = 0
Game_on = False


def arena_generator(player):
    """Generate a fresh shuffled 5x5 arena containing unique integers 1-25."""
    pool = list(range(1, 26))
    random.shuffle(pool)

    if player == 1:
        player1_arena.clear()
        for i in range(5):
            player1_arena.append(pool[i * 5 : (i + 1) * 5])
    elif player == 2:
        player2_arena.clear()
        for i in range(5):
            player2_arena.append(pool[i * 5 : (i + 1) * 5])
    else:
        raise ValueError(f"Invalid player number: {player}. Expected 1 or 2.")


def reset_game():
    """Reset all game state and generate fresh arenas for both players."""
    global number_count, count1, count2, Game_on

    player1_marked[:] = [[False] * 5 for _ in range(5)]
    player2_marked[:] = [[False] * 5 for _ in range(5)]
    player1_wpatterns[:] = [list(p) for p in ORIGINAL_WPATTERNS]
    player2_wpatterns[:] = [list(p) for p in ORIGINAL_WPATTERNS]
    overall_marked.clear()
    number_count = 0
    count1 = 0
    count2 = 0
    Game_on = True

    arena_generator(1)
    arena_generator(2)


def bingo1(a):
    """
    Validate a selected number (1-25) and atomically mark it in both arenas.
    Returns True if marking succeeded, False otherwise.
    """
    global number_count, Game_on

    if not Game_on:
        return False

    # Reject booleans (subclass of int in Python) and non-integers
    if isinstance(a, bool) or not isinstance(a, int):
        return False

    if a in overall_marked:
        return False

    if a not in range(1, 26):
        return False

    pos1 = None
    pos2 = None
    found1 = False
    found2 = False

    # Search Player 1 arena
    for row, number_list in enumerate(player1_arena):
        for col, number in enumerate(number_list):
            if number == a:
                pos1 = (row, col)
                found1 = True
                break
        if found1:
            break

    # Search Player 2 arena
    for row, number_list in enumerate(player2_arena):
        for col, number in enumerate(number_list):
            if number == a:
                pos2 = (row, col)
                found2 = True
                break
        if found2:
            break

    if not (found1 and found2):
        return False

    r1, c1 = pos1
    r2, c2 = pos2

    # Atomic update: only mutate if both matrices agree the cell is unmarked
    if not player1_marked[r1][c1] and not player2_marked[r2][c2]:
        player1_marked[r1][c1] = True
        player2_marked[r2][c2] = True
        overall_marked.append(a)
        number_count += 1
        return True

    return False


def checkWin_player(player_patterns, player_marked, player):
    """
    Check all remaining winning patterns for the given player (1 or 2).
    Removes every completed pattern and returns True if completed count >= 5.
    """
    global count1, count2

    for pattern in player_patterns[:]:
        completed = True
        for row, col in pattern:
            if not player_marked[row][col]:
                completed = False
                break
        if completed:
            player_patterns.remove(pattern)
            if player == 1:
                count1 += 1
            elif player == 2:
                count2 += 1

    if player == 1 and count1 >= 5:
        return True
    if player == 2 and count2 >= 5:
        return True
    return False


def get_completed_patterns(marked):
    """Return all completed pattern coordinate lists for a marking matrix."""
    return [p for p in ORIGINAL_WPATTERNS if all(marked[r][c] for r, c in p)]


def get_system_choice():
    """
    Fair smart AI pick for the System (Player 2).
    Strictly inspects ONLY Player 2's own arena, markings, and remaining patterns.
    Never accesses Player 1's board or markings.
    """
    cell_scores = {}

    for pattern in player2_wpatterns:
        marked_in_pattern = sum(1 for r, c in pattern if player2_marked[r][c])
        unmarked_cells = [(r, c) for r, c in pattern if not player2_marked[r][c]]
        if not unmarked_cells:
            continue

        # Strongly prioritize lines closest to completion (4 > 3 > 2 > 1 > 0)
        # with a natural tie-breaker favoring cells shared by multiple active lines.
        weight = (marked_in_pattern + 1) ** 3
        for cell in unmarked_cells:
            cell_scores[cell] = cell_scores.get(cell, 0) + weight

    if cell_scores:
        best_score = max(cell_scores.values())
        best_cells = [cell for cell, score in cell_scores.items() if score == best_score]
        r, c = random.choice(best_cells)
        return player2_arena[r][c]

    fallback = [
        player2_arena[r][c]
        for r in range(5)
        for c in range(5)
        if not player2_marked[r][c]
    ]
    return random.choice(fallback) if fallback else None


def get_score(player):
    """Return the number of completed lines (0-12) for player 1 or 2."""
    if player == 1:
        return count1
    if player == 2:
        return count2
    return 0


def evaluate_turn():
    """
    Evaluate both players' win conditions and exhaustion draw after a valid mark.
    Returns one of: 'draw_both', 'p1_win', 'p2_win', 'draw_exhaust', 'continue'.
    """
    global Game_on

    p1_won = checkWin_player(player1_wpatterns, player1_marked, 1)
    p2_won = checkWin_player(player2_wpatterns, player2_marked, 2)

    if p1_won and p2_won:
        Game_on = False
        return "draw_both"
    if p1_won:
        Game_on = False
        return "p1_win"
    if p2_won:
        Game_on = False
        return "p2_win"
    if len(overall_marked) == 25:
        Game_on = False
        return "draw_exhaust"
    return "continue"
