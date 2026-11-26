from box_widget import BoxWidget, scan_items as _scan_dir
import os

GAMES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "games")


def scan_games():
    return _scan_dir(GAMES_DIR)


if __name__ == "__main__":
    BoxWidget(title="GAMES", folder_name="games", state_filename="games_state.json", default_y=40)
