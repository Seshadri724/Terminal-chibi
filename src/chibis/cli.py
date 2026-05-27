"""
Command line interface for Terminal Chibis.
Exposes subparsers for listing chibis, sending notifications, tracking achievements, diagnostic checks, and config details.
"""

import argparse
import sys
from pathlib import Path
from typing import List

from chibis.app import ChibisApp
from chibis.config import CONFIG_FILE, SAVES_DIR, ChibisConfig
from chibis.character.registry import CharacterRegistry

def cmd_list():
    """List all available characters."""
    registry = CharacterRegistry()
    registry.scan()
    print("\n🐾 AVAILABLE CHIBIS:")
    print("=" * 50)
    for chibi in registry.list_all():
        tags = f" [{', '.join(chibi.tags)}]" if chibi.tags else ""
        print(f"• {chibi.name:<12} - {chibi.description}{tags}")
    print("\nAdopt a companion using: chibis --character <name>\n")

def cmd_say(message: str):
    """Send a notification bubble to the running companion."""
    ipc_path = SAVES_DIR / "ipc_msg.txt"
    try:
        ipc_path.write_text(message, encoding="utf-8")
        print(f"✓ Message sent to running companion: {message!r}")
    except Exception as e:
        print(f"Error sending message: {e}")

def cmd_achievements():
    """List achievements and progress."""
    config = ChibisConfig()
    registry = CharacterRegistry()
    registry.scan()
    char_name = config.character
    if not registry.has(char_name):
        available = registry.list_names()
        char_name = available[0] if available else "codex"
    
    from chibis.config import CharacterMemory
    from chibis.mind.achievements import AchievementTracker
    
    memory = CharacterMemory(char_name)
    tracker = AchievementTracker(memory)
    
    print(f"\n🏆 ACHIEVEMENTS & PROGRESS FOR {char_name.upper()}:")
    print("=" * 60)
    print(f"Visits: {memory.visits} | Streak: {memory.streak_days} days | Interactions: {memory.total_interactions}\n")
    
    for ach in tracker.get_all_status():
        status = "✅" if ach["unlocked"] else "🔒"
        reward = f" (Reward: {ach['reward']})" if ach["reward"] else ""
        print(f"{status} {ach['name']:<18} - {ach['description']}{reward}")
    print()

def cmd_doctor():
    """Perform compatibility checks on the terminal environment."""
    import os
    print("\n🩺 TERMINAL CHIBIS DIAGNOSTICS:")
    print("=" * 50)
    
    # 1. Platform Info
    print(f"OS Platform:        {sys.platform}")
    print(f"Python Version:     {sys.version.split()[0]}")
    
    # 2. Terminal Info
    term_env = os.environ.get("TERM", "None")
    term_program = os.environ.get("TERM_PROGRAM", "None")
    print(f"TERM Variable:      {term_env}")
    print(f"TERM_PROGRAM:       {term_program}")
    
    # 3. Size check
    try:
        columns, lines = os.get_terminal_size()
        print(f"Terminal Size:      {columns}x{lines} cells")
        if columns < 40 or lines < 15:
            print("⚠️  Warning: Terminal size is very small. Recommended size is at least 80x24.")
        else:
            print("✓  Terminal size is optimal.")
    except Exception:
        print("⚠️  Could not detect terminal size programmatically.")
        
    # 4. Color capabilities
    colorterm = os.environ.get("COLORTERM", "")
    if "truecolor" in colorterm or "24bit" in colorterm:
        print("✓  Truecolor (24-bit RGB) is officially supported by terminal environment.")
    else:
        print("ℹ  COLORTERM is not set to truecolor. Colors will still display via ANSI but may fallback depending on emulator capabilities.")
    
    # 5. Configuration check
    print(f"Config Directory:   {CONFIG_FILE.parent}")
    print(f"Save Directory:     {SAVES_DIR}")
    if CONFIG_FILE.exists():
        print("✓  Configuration file exists and is healthy.")
    else:
        print("ℹ  Configuration file does not exist yet. Running the app will generate default config.")
    print()

def cmd_config():
    """Display the configuration file and its location."""
    print(f"\n⚙️  CONFIGURATION MANAGEMENT:")
    print("=" * 50)
    print(f"Config File Path:  {CONFIG_FILE}")
    if CONFIG_FILE.exists():
        print("\nCurrent Configuration Contents:")
        print("-" * 50)
        try:
            print(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Error reading file: {e}")
        print("-" * 50)
    else:
        print("\nNo configuration file exists yet. Default settings are in use.")
        print("Run `chibis` once to generate the default configuration file.")
    print("\nYou can edit this file in any text editor.\n")

def app():
    """Main CLI entry point."""
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

    parser = argparse.ArgumentParser(
        description="Terminal Chibis — The living terminal companion (Tamagotchi for developers).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  chibis                       Launch companion (using config character)
  chibis --character neko      Launch with a specific character
  chibis list                  List available characters
  chibis say "Hello!"          Show speech bubble above running companion
  chibis achievements          View achievements & stats
  chibis doctor                Diagnose terminal compatibility
  chibis config                Show configuration file location & settings
"""
    )
    
    parser.add_argument("-c", "--character", help="Launch companion with specific character.")
    parser.add_argument("-d", "--debug", action="store_true", help="Enable debug logging to file.")
    
    # Use subparsers to cleanly handle positional subcommands
    subparsers = parser.add_subparsers(dest="command", help="Subcommands")
    
    subparsers.add_parser("list", help="List all installed characters.")
    say_parser = subparsers.add_parser("say", help="Send a speech notification to running companion.")
    say_parser.add_argument("message", help="The text message to show in the speech bubble.")
    subparsers.add_parser("achievements", help="Show current achievements and progress.")
    subparsers.add_parser("doctor", help="Run compatibility checks on the terminal emulator.")
    subparsers.add_parser("config", help="Show the configuration file settings.")
    
    args = parser.parse_args()
    
    if args.debug:
        import logging
        try:
            logging.basicConfig(
                filename=SAVES_DIR.parent / "chibis.log",
                level=logging.DEBUG,
                format="%(asctime)s [%(levelname)s] %(message)s"
            )
            logging.debug("Debug logging initialized from CLI.")
        except Exception:
            pass
    
    if args.command == "list":
        cmd_list()
    elif args.command == "say":
        cmd_say(args.message)
    elif args.command == "achievements":
        cmd_achievements()
    elif args.command == "doctor":
        cmd_doctor()
    elif args.command == "config":
        cmd_config()
    else:
        # Default: launch app
        try:
            chibi_app = ChibisApp(character_name=args.character)
            # Pass debug status to app if needed
            if args.debug:
                import logging
                logging.debug(f"Launching app with character: {chibi_app.character.name}")
            chibi_app.run()
        except KeyboardInterrupt:
            # Safety exit fallback
            print("\nGoodbye, Operator.\n")
            sys.exit(0)
