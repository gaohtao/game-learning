from klotski.board import apply_move, is_won, parse_layout
from klotski.layouts import LAYOUTS
from klotski.solver import choose_move, solve

NEAR_WIN = ("1GG2", "A34B", "ACCB", "DCCE", "D..E")


def _replay(state, path):
    current = state
    for pid, direction in path:
        current = apply_move(current, pid, direction)
    return current


def test_bfs_dfs_and_astar_solve_near_win():
    state = parse_layout("一步过关", NEAR_WIN)
    for algorithm in ("bfs", "dfs", "astar"):
        path = solve(state, algorithm=algorithm)
        assert path == [(1, "down")]
        assert is_won(_replay(state, path))


def test_choose_move_returns_legal_step():
    state = LAYOUTS[9][1]
    move = choose_move(state, algorithm="astar")
    assert move is not None
    pid, direction = move
    moved = apply_move(state, pid, direction)
    assert moved != state


def test_all_twenty_openings_are_solvable():
    for index, (name, state) in enumerate(LAYOUTS, 1):
        path = solve(state, algorithm="astar")
        assert path is not None, f"第 {index} 局无解: {name}"
        assert is_won(_replay(state, path)), f"第 {index} 局回放失败: {name}"
        bfs_path = solve(state, algorithm="bfs")
        assert bfs_path is not None, f"第 {index} 局广度优先无解: {name}"
        assert len(bfs_path) == len(path)
