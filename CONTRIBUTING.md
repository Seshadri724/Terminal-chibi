# Contributing to Terminal Chibis 🐾

Thank you for your interest in making Terminal Chibis even better! This guide will help you get started with contributing code or creating custom companion characters.

---

## 🛠️ Code Contributions

1. **Fork & Clone**: Clone the repository and checkout a new feature branch.
2. **Virtual Environment**: Create a virtual environment and run the tests:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
   python -m unittest discover -s tests
   ```
3. **Coding Guidelines**:
   - Keep the core package dependency-free (pure Python standard library).
   - Write unit tests for new features.
   - Use descriptive docstrings and type hints.

---

## 🎨 Creating Custom Chibi Characters (`.chibi` format)

Terminal Chibis loads characters dynamically from `.chibi` JSON files. You can place your custom characters in `~/.local/share/chibis/characters/` (Linux/macOS), `%APPDATA%/Local/chibis/characters/` (Windows), or in a local `./characters/` project folder.

### Character File Structure Spec

A `.chibi` file contains metadata, evolution stages with animations, and dialogue trees:

```json
{
  "meta": {
    "name": "my_chibi",
    "display_name": "My Chibi",
    "author": "Your Name",
    "version": "1.0.0",
    "description": "A brief description of your pet",
    "tags": ["cute", "custom"]
  },
  "stages": {
    "PROTO": {
      "grid_size": 8,
      "glow_color": [0, 212, 255],
      "palette": {
        ".": null,
        "k": [40, 44, 52],
        "c": [0, 212, 255]
      },
      "animations": {
        "idle": [
          [
            "..cc..",
            ".ckkc.",
            "......"
          ]
        ]
      }
    }
  },
  "dialogue": {
    "greeting_first": "Hello Operator!",
    "greeting_return": "Welcome back!",
    "random": [
      "Keep up the great work!",
      "Did you write tests for that code?"
    ]
  }
}
```

### 1. Metadata (`meta`)

- `name`: Lowercase, alphanumeric identifier (matches the file base name).
- `display_name`: Nice capitalized name displayed in the UI.
- `author`, `version`, `description`, `tags`: Explanatory fields.

### 2. Evolution Stages (`stages`)

The stages object should contain configurations for the evolution stages: `PROTO` (starter), `MARK-I`, `MARK-II`, and `ASCENDED`. 
Each stage defines:
- `grid_size`: Pixel size (e.g. `8`, `16`, `24`, `32`).
- `glow_color`: RGB list `[R, G, B]` matching the border color of the clock/bubble widgets.
- `palette`: Character maps pointing to RGB color lists or `null` for transparency.
- `animations`: A dictionary containing animation arrays of 2D pixel grids:
  - `idle`: Main ambient loops.
  - `blink`: Blink frames.
  - `wave`: Greeting wave frames.
  - `think`: Idle thinking animation.
  - `sleep`: Sleep cycle frames.
  - `react`: Interaction state triggers.

### 3. Dialogue (`dialogue`)

- `greeting_first`: Text shown on the very first boot.
- `greeting_return`: Text shown on standard returning boots (can contain `{days}` or `{visits}` format templates).
- `greeting_long_absence`: Text shown if absent for more than 7 days.
- `random`: An array of random comments displayed when manually interacting with the chibi.
