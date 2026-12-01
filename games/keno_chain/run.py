"""Generate the books and exact lookup tables of Keno Chain.

Usage (from the math-sdk root):
    uv run python games/keno_chain/run.py

Every mode is enumerated in full. Rounds with the same win (same hits, best run and lucky values
drawn, on a board with the same number of lucky numbers) form a class; every class is published
the same number of times, each copy with a draw order of the class and its own numbers, at least
100,000 books per mode. A purchase of a bonus level is five draws; its total has an exact
distribution (bonus_calculations.py) and every book carries its share of it. Weights come from
game_weights.py. The design is in MATH.md.

Afterwards, from the math-sdk root:
    uv run python games/keno_chain/verify_books.py
    uv run python -m utils.rgs_verification -g keno_chain
"""

import glob
import os

from gamestate import GameState
from game_config import GameConfig
from game_calculations import mode_classes
from game_weights import write_exact_lookups
from bonus_calculations import Bonus, book_plan
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":
    config = GameConfig()
    gamestate = GameState(config)
    num_sim_args = {}
    for bm in config.bet_modes:
        mode = bm.get_name()
        level, picks, _, _ = config.mode_parts(mode)
        if level in config.bonus_levels:  # one book per entry of the mode's plan
            num_sim_args[mode] = len(book_plan(Bonus(level, picks, keep_layers=False), config.min_books))
            continue
        classes = len(gamestate.classes_for(mode)[0])
        num_sim_args[mode] = classes * -(-config.min_books // classes)
    create_books(gamestate, config, num_sim_args, 300000, 1, True, False)  # one batch: batches drop a remainder
    generate_configs(gamestate)
    # create_books leaves a books_<mode>.verification.json per mode. With every mode made in one
    # call, each of those files also counts the modes made before it, and the SDK's format check
    # trusts them when they exist. Without them it reads the books themselves.
    for sidecar in glob.glob(os.path.join(config.library_path, "configs", "books_*.verification.json")):
        os.remove(sidecar)
    for mode, r in write_exact_lookups(config).items():
        print(f"{mode:12s} books={r['books']:6d} classes={r['classes']:5d} rtp={100 * r['rtp']:.4f}%")
