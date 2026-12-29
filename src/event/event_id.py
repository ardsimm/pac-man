from enum import Enum


class EventId(Enum):

    # System events
    QUIT = 100
    KEY_DOWN = 101

    # Game events
    GAME_OVER = 200
    GAME_WON = 201
    SUPER_PACGUM_EATEN = 202
    GHOST_SCATTER_START = 203
    GHOST_SCATTER_END = 204
    GHOST_FRIGHTEN_START = 205
    GHOST_FRIGHTEN_END = 206
    PACMAN_DEATH = 207

    # Navigation events
    NAVIGATE_TO = 300

    # User events
    MOVE_UP = 400
    MOVE_RIGHT = 401
    MOVE_DOWN = 402
    MOVE_LEFT = 403
    PAUSE = 404
    MENU = 405
    DEBUG_NEXT_LEVEL = 406
