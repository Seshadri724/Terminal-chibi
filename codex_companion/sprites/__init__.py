# Sprites initialization
from .proto import SPRITES as PROTO_SPRITES
from .mark_i import SPRITES as MARK_I_SPRITES
from .mark_ii import SPRITES as MARK_II_SPRITES
from .ascended import SPRITES as ASCENDED_SPRITES

SPRITES_BY_STAGE = {
    "PROTO": PROTO_SPRITES,
    "MARK-I": MARK_I_SPRITES,
    "MARK-II": MARK_II_SPRITES,
    "ASCENDED": ASCENDED_SPRITES
}
