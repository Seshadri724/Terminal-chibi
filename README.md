# ⚡ CODEX COMPANION v1.0 ⚡
### *The Living Terminal Oracle & Chibi Companion*

---

> *"The terminal is not a limitation. It is a canvas painted in light, carved in code, animated by will alone."*

**Codex Companion** is a zero-dependency, cross-platform terminal chibi companion that lives, reacts, and grows in your CLI. Written in native Python 3, it requires no external graphics libraries and runs natively on Windows, macOS, and Linux.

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
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔥 Key Features

- 🎨 **24-bit True Color (RGB) Half-Block Renderer**: Utilizes vertical sub-pixel drawing (`▀`, `▄`) to double terminal display resolution.
- ⚙️ **Cross-Platform CLI Input/Output Engine**: Supports Linux/macOS raw termios modes and native Windows Virtual Console processing via ctypes APIs.
- 🧠 **Emotional Finite State Machine (FSM)**: Simulates state cycles including `idle`, `blink`, `wave`, `think`, `react`, and automatic `sleep` after 5 minutes of inactivity.
- 💬 **Speech Bubble System**: Word-wrapped layouts with typewriter letter-printing and blinking terminal cursors.
- 🕒 **Dynamic Clock Widget**: Displays real-time calendar and clock with 3D drop-shadow borders (`░`, `▒`, `▓`).
- ✨ **Ambient Particle Engine**: Simulates floaty sparkles that orbit the bot in `ASCENDED` stage and emit bursts on jumps, lands, and evolution triggers.
- 💾 **Persistent JSON Memory**: Saves visit logs, friendship score, mood multipliers, and timestamp data in `~/.codex_companion.json`.
- 📦 **Single Executable Bundle**: Packaged into a portable `.pyz` python zipapp archive that runs anywhere.

---

## 🚀 Quick Start

Ensure you have **Python 3.8+** installed.

### Option 1: Standalone Execution (Recommended)
You can directly run the pre-built standalone zipapp executable:
```bash
python codex.pyz
```

### Option 2: Module Run
Run the raw package folder directly:
```bash
python -m codex_companion
```

---

## 🎮 Controls

| Command | Action | Description |
|---|---|---|
| `[q]` | **Quit** | Gracefully restores normal terminal buffer, saves memory state, and exits. |
| `[Space]` | **Jump / Interact** | Companion performs physics-based jump, wiggles, and types a random dialogue comment. |
| `[a]` / `[d]` / `[←]` / `[→]` | **Move Left/Right** | Moves companion horizontally. Companion flips to face walking direction. |
| `[e]` | **Evolution Test** | Manually cycles through the four evolution stages. |

---

## ⚗️ Evolution Stages

The companion grows and changes shape as the operator runs it:

1. **PROTO** (Visits 0 - 9):
   - Baby bot (8x8 pixel grid). Very small and simple.
2. **MARK-I** (Visits 10 - 49):
   - Growing robot (16x16 pixel grid) equipped with a small receiver antenna.
3. **MARK-II** (Visits 50 - 199):
   - Full armored chassis (24x24 pixel grid) featuring shoulder panels and an active thermal core.
4. **ASCENDED** (Visits >= 200):
   - Chibi deity (32x32 pixel grid) surrounded by floating wing constructs, a halo, and continuous particle emit streams.

---

## 📁 Project Structure

```text
codex_companion/
│
├── __init__.py          # Metadata configuration
├── __main__.py          # Executable entry hook
├── main.py              # Main loop, physics engine, double-buffer renderer
├── terminal.py          # OS console configurations and key interceptors
├── sprite.py            # Half-block conversion algorithms
├── clock.py             # Calendar clock card rendering
├── bubble.py            # Word wrapper and typewriter dialog
├── particles.py         # Particle vector math engine
│
└── sprites/             # Sprite grid database
    ├── __init__.py
    ├── proto.py         # Baby sprites
    ├── mark_i.py        # Grown up sprites
    ├── mark_ii.py       # Full armored sprites
    └── ascended.py      # Deity sprites
```

---

## 🛠️ How to Rebuild/Repackage

If you modify sprite grids or logic code, you can rebuild the executable with the automated builder script:
```bash
python C:\Users\seshu\.gemini\antigravity-ide\brain\86c7aa34-ad6a-409f-8983-1e0f7d9a7e47\scratch\build_zipapp.py
```
This copies the files to a temporary sandbox, inserts the launcher hooks, compiles `codex.pyz`, and cleans the directory layout.

---

## 🧙 Wisdom of the Artificer

> *"Profile your frame render time. If you're doing too much in one frame, pre-render. Always restore the terminal on exit - a broken terminal after a crash is the mark of a novice."*

Keep the terminal alive.
