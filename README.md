# 🐾 Terminal Chibis — The Living Terminal Companion 🐾
### *A Tamagotchi for Developers — Lives, Reacts, and Grows in Your Shell*

---

> *"The terminal is not a limitation. It is a canvas painted in light, carved in code, and animated by your workflow."*

**Terminal Chibis** is a zero-dependency, production-grade terminal pet platform written in pure Python. It supports cross-platform raw console modes and true 24-bit RGB colors. Watch your chibis run, jump, sleep, and evolve based on how often you visit and interact with them.

---

## 📸 Render Layout Preview

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│                                                           ╔══ 14:37:22 ══╗   │
│                                                           ║  MON MAY 17  ║   │
│          ╭──────────────────────╮                         ╚══════════════╝   │
│          │ HELLO, OPERATOR.     │                                            │
│          │ VISIT #42. MOOD: ██  │                                            │
│          ╰──────────────────────╯                                            │
│                    ▲                                                          │
│              ╔═════╧═════╗                                                   │
│              ║  ◉     ◉  ║   ← face changes per state                       │
│              ║    ‿‿‿    ║                                                   │
│              ╚═══╦═╦═╦═══╝                                                   │
│                ██║ ║ ║██                                                      │
│               █████████                                                      │
│              ██  ███  ██                                                      │
│              ▀   ▀ ▀   ▀                                                     │
│                                                                              │
│  [q] quit  [space] jump/interact  [a/d/←→] move  [e] cycle stages            │
│  Pet: Codex | Stage: PROTO | Mood: NOMINAL                                   │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## ⚡ Key Features

- 🎨 **24-bit True Color (RGB) Sub-pixel Rendering**: Utilizes vertical terminal half-blocks (`▀`, `▄`) to display beautiful pixel-art characters directly in raw terminal space.
- ⚡ **Double-Buffered Render Engine**: Diff-based screen redraws output only modified cells, reducing idle CPU usage to **under 1%**.
- 🧠 **Dynamic Character Registry**: Automatically scans, discovers, and registers `.chibi` character definitions from user directories (`~/.local/share/chibis/characters/` or project-local `./characters/`).
- 🏆 **Deep Gamification**: Built-in achievement tracker and visit-streak counter. Unlocking achievements rewards you with unique dialogues, states, and cosmetic unlocks.
- 💬 **Speech & Notification System**: Supports a typing-animated speech bubble with word wrapping. Integrates external signals via the `say` subcommand.
- 🕒 **Ambient Particle System**: Orbiting particle vectors and physics-based bursts (jumps, landings, evolution blasts).
- 🩺 **Diagnostic Doctor Mode**: Built-in CLI health inspector to check terminal capabilities (ANSI, Truecolor, dimensions).

---

## 🚀 Installation & Run

Terminal Chibis is self-contained and has **zero external dependencies**.

### Running from source:
Clone the repository and run as a module:
```bash
python -m chibis
```

### CLI Command List:
```bash
# Launch default character
python -m chibis

# Adopt/launch a specific character
python -m chibis --character neko

# List discovered character packs
python -m chibis list

# View achievements and progression stats
python -m chibis achievements

# Show speech bubble message on the running pet
python -m chibis say "Deploy completed successfully! ✅"

# Perform compatibility diagnostics on the terminal
python -m chibis doctor

# Show configurations and file location paths
python -m chibis config
```

---

## 🎮 Controls

| Command | Action | Description |
|---|---|---|
| `[q]` or `[Ctrl+C]` | **Quit** | Gracefully restores original terminal mode, saves memory state, and exits. |
| `[Space]` | **Jump / Interact** | Physics-based jump. Wakes up the chibi from sleep, increments friendship, and spawns particles. |
| `[a]` / `[d]` / `[←]` / `[→]` | **Move Left/Right** | Wiggles and runs horizontally, flipping to face direction of movement. |
| `[e]` | **Evolution Test** | Manually cycle through evolution stages (`PROTO` → `MARK-I` → `MARK-II` → `ASCENDED`). |

---

## 🐾 Built-in Starters

1. **Codex**: The classic glowing cyber-bot that evolves into a winged chibi deity.
2. **Neko**: A playful pink kitty that purrs in your terminal and plays on click.
3. **Turtle**: A slow, quiet green terminal turtle that watches you write code and blinks slowly.

---

## 📁 Customization & File Paths

Terminal Chibis adheres to XDG directory specifications:
- **Configurations**: `~/.config/chibis/config.toml` (XDG_CONFIG_HOME)
- **Character Saves**: `~/.local/share/chibis/saves/*.json` (XDG_DATA_HOME)
- **Custom Chibis**: Place `.chibi` character packs in `~/.local/share/chibis/characters/` to register them automatically.
