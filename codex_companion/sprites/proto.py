# PROTO Stage (8x8 pixels)
# Cute baby bot

PALETTE = {
    '.': None,              # Transparent
    'k': (40, 44, 52),      # Dark chassis
    'b': (0, 212, 255),     # Glowing Cyan/Blue Body
    'w': (255, 255, 255),   # White (Highlights)
    'e': (0, 255, 180),     # Glowing Mint Green (Eyes)
    'r': (255, 99, 132),    # Pastel Red (Blush)
    'y': (255, 204, 0),     # Neon Yellow
}

SPRITES = {
    'palette': PALETTE,
    'idle': [
        [
            "..bbbb..",
            ".bbbbbb.",
            "bwebbewb",
            "bbbbbbbb",
            ".bbbbbb.",
            "..bbbb..",
            "...bb...",
            "..b..b.."
        ],
        [
            "........",
            "..bbbb..",
            ".bbbbbb.",
            "bwebbewb",
            "bbbbbbbb",
            ".bbbbbb.",
            "..bbbb..",
            "..bbbb.."
        ]
    ],
    'blink': [
        [
            "..bbbb..",
            ".bbbbbb.",
            "bwbbbbwb",
            "bbbbbbbb",
            ".bbbbbb.",
            "..bbbb..",
            "...bb...",
            "..b..b.."
        ]
    ],
    'wave': [
        [
            "..bbbb..",
            ".bbbbbb.",
            "bwebbewb",
            "bbbbbbbb",
            "ybbbbbb.",
            ".bbbbbb.",
            "..bbbb..",
            "..b..b.."
        ],
        [
            "..bbbb.y",
            ".bbbbbb.",
            "bwebbewb",
            "bbbbbbbb",
            ".bbbbbb.",
            "..bbbb..",
            "...bb...",
            "..b..b.."
        ]
    ],
    'think': [
        [
            "..bbbb.y",
            ".bbbbbb.",
            "bwbbbewb",
            "bbbbbbbb",
            ".bbbbbb.",
            "..bbbb..",
            "...bb...",
            "..b..b.."
        ],
        [
            "..bbbb..",
            ".bbbbbby",
            "bwebbbwb",
            "bbbbbbbb",
            ".bbbbbb.",
            "..bbbb..",
            "...bb...",
            "..b..b.."
        ]
    ],
    'sleep': [
        [
            "..kkkk..",
            ".kkkkkk.",
            "kwkkkkwk",
            "kkkkkkkk",
            ".kkkkkk.",
            "..kkkk..",
            "...kk...",
            "........"
        ],
        [
            "........",
            "..kkkk..",
            ".kkkkkk.",
            "kwkkkkwk",
            "kkkkkkkk",
            ".kkkkkk.",
            "..kkkk..",
            "...kk..."
        ]
    ],
    'react': [
        [
            "..bbbb..",
            ".bbbbbb.",
            "bwrrbwrb",
            "bbbbbbbb",
            ".brrrb..",
            "..bbbb..",
            "..bbbb..",
            ".b....b."
        ],
        [
            ".bbbbbb.",
            "bbbbbbbb",
            "bwrrbwrb",
            "bbbbbbbb",
            ".brrrb..",
            ".bbbbbb.",
            "..bbbb..",
            "b......b"
        ]
    ]
}
