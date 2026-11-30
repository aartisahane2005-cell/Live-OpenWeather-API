import argparse
import sys

# Entry point decides whether to launch CLI or GUI

def main():
    parser = argparse.ArgumentParser(description="Weather App – CLI or GUI launcher.")
    parser.add_argument("--mode", choices=["cli", "gui"], default=None,
                        help="Select interface mode: 'cli' for command line, 'gui' for Tkinter window.")
    args, remaining = parser.parse_known_args()
    # If no explicit mode, show a simple prompt
    mode = args.mode
    if not mode:
        print("Select interface mode:\n1) CLI\n2) GUI")
        choice = input("Enter 1 or 2: ").strip()
        mode = {"1": "cli", "2": "gui"}.get(choice, "cli")
    if mode == "cli":
        # Forward all remaining args to cli_app
        from cli_app import main as cli_main
        # Reconstruct sys.argv for cli_app (skip the current script name and mode args)
        sys.argv = [sys.argv[0]] + remaining
        cli_main()
    else:
        from gui_app import WeatherGUI
        app = WeatherGUI()
        app.mainloop()

if __name__ == "__main__":
    main()
