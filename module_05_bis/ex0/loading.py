import importlib
from types import ModuleType

REAGENTS: dict[str, str] = {
    "pandas": "Data manipulation",
    "numpy": "Numerical computation",
}


def check_reagent(name: str, purpose: str) -> bool:
    try:
        module: ModuleType = importlib.import_module(name)
    except ImportError:
        print(f"[MISSING] {name} - {purpose} not available")
        return False
    version: str = getattr(module, "__version__", "unknown")
    print(f"[OK] {name} ({version}) - {purpose} ready")
    return True


def show_install_help(missing: list[str]) -> None:
    print("\nSome reagents are missing. Install them with:")
    print("  pip:    pip install -r ex0/requirements.txt")
    print("  Poetry: poetry install")
    print(f"\nMissing: {', '.join(missing)}")


def show_comparison() -> None:
    print("\npip vs Poetry:")
    print("requirements.txt declares what to install; "
          "pip resolves it at install time.")
    print("pyproject.toml declares the same constraints, and Poetry pins "
          "the resolved")
    print("versions in poetry.lock so every install is identical.")


def main() -> None:
    print("\nREAGENT STATUS: Loading reagents...\n")
    print("Checking dependencies:")
    missing: list[str] = []
    for name, purpose in REAGENTS.items():
        if not check_reagent(name, purpose):
            missing.append(name)
    if missing:
        show_install_help(missing)
        return
    show_comparison()
    print("\nAll reagents present and accounted for.")


if __name__ == "__main__":
    main()
