import os
import site
import sys


def is_in_venv() -> bool:
    # Return True if the interpreter runs inside a virtual environment
    return sys.prefix != sys.base_prefix


def get_site_packages() -> str:
    # Return the path where packages get installed for this interpreter
    paths: list[str] = site.getsitepackages()
    if paths:
        return paths[0]
    return "Unknown"


def show_global() -> None:
    print("\nLABORATORY STATUS: You are working in the open\n")
    print(f"Current Python: {sys.executable}")
    # Absolute path of the Python interpreter executable.
    print("Virtual Environment: None detected\n")
    print("WARNING: You are in the global environment!")
    print("Every reagent you install here leaks into the whole system.\n")
    print("To seal the laboratory, run:")
    print("python3 -m venv lab_env")
    print("source lab_env/bin/activate # On Unix")
    print("lab_env\\Scripts\\activate # On Windows\n")
    print("Then run this program again.")


def show_virtual() -> None:
    print("\nLABORATORY STATUS: The laboratory is sealed\n")
    print(f"Current Python: {sys.executable}")
    print(f"Virtual Environment: {os.path.basename(sys.prefix)}")
    # returns the final component of a path
    print(f"Environment Path: {sys.prefix}\n")
    # the path of your current Python environment
    print("SUCCESS: You are working in an isolated environment!")
    print("Safe to install reagents without affecting")
    print("the global system.\n")
    print("Reagent installation path:")
    print(get_site_packages())


def main() -> None:
    if is_in_venv():
        show_virtual()
    else:
        show_global()


if __name__ == "__main__":
    main()
