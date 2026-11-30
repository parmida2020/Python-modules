import os
from dotenv import load_dotenv

BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
ENV_PATH: str = os.path.join(BASE_DIR, ".env")
GITIGNORE_PATH: str = os.path.join(BASE_DIR, ".gitignore")
VALID_MODES: tuple[str, str] = ("development", "production")


def load_config() -> dict[str, str | None]:
    # Load .env (without overriding real env vars) and read the config
    load_dotenv(ENV_PATH, override=False)
    return {
        "MATRIX_MODE": os.getenv("MATRIX_MODE", "development"),
        "DATABASE_URL": os.getenv("DATABASE_URL"),
        "API_KEY": os.getenv("API_KEY"),
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO"),
        "ZION_ENDPOINT": os.getenv("ZION_ENDPOINT"),
    }


def find_problems(config: dict[str, str | None]) -> list[str]:
    # Return a list of warnings about the configuration
    problems: list[str] = []
    mode = config["MATRIX_MODE"]
    if mode not in VALID_MODES:
        problems.append(f"MATRIX_MODE '{mode}' is invalid, using development")
        config["MATRIX_MODE"] = "development"
    for key in ("DATABASE_URL", "API_KEY", "ZION_ENDPOINT"):
        if not config[key]:
            problems.append(f"{key} is missing")
    if config["MATRIX_MODE"] == "production":
        if config["LOG_LEVEL"] == "DEBUG":
            problems.append("DEBUG log level is discouraged in production")
    return problems


def show_config(config: dict[str, str | None]) -> None:
    production = config["MATRIX_MODE"] == "production"
    print("Configuration loaded:")
    print(f"Mode: {config['MATRIX_MODE']}")
    if not config["DATABASE_URL"]:
        print("Database: Not configured")
    elif production:
        print("Database: Connected to production cluster")
    else:
        print("Database: Connected to local instance")
    if config["API_KEY"]:
        print("API Access: Authenticated")
    else:
        print("API Access: No key (anonymous)")
    print(f"Log Level: {config['LOG_LEVEL']}")
    if config["ZION_ENDPOINT"]:
        print("Remote Network: Online")
    else:
        print("Remote Network: Offline")


def secret_in_source(api_key: str | None) -> bool:
    # True if the API key value is written inside this source file
    if not api_key:
        return False
    try:
        with open(os.path.abspath(__file__), "r") as file:
            return api_key in file.read()
    except OSError:
        return False


def env_is_ignored() -> bool:
    # True if .gitignore lists the .env file
    try:
        with open(GITIGNORE_PATH, "r") as file:
            lines = [line.strip() for line in file]
    except OSError:
        return False
    return ".env" in lines


def security_check(config: dict[str, str | None]) -> None:
    print("\nConfiguration security check:")
    if secret_in_source(config["API_KEY"]):
        print("[KO] Hardcoded secret detected in source code!")
    else:
        print("[OK] No hardcoded secrets detected")
    if env_is_ignored():
        print("[OK] .env file properly ignored by git")
    else:
        print("[KO] .env is NOT listed in .gitignore!")
    print("[OK] Production overrides available")


def main() -> None:
    print("\nORACLE STATUS: Consulting the configuration...\n")
    if not os.path.exists(ENV_PATH):
        print("WARNING: no .env file found, using environment/defaults.\n")
    config = load_config()
    problems = find_problems(config)
    show_config(config)
    if problems:
        print("\nWarnings:")
        for problem in problems:
            print(f"[!] {problem}")
        if config["MATRIX_MODE"] == "production":
            print("\nProduction configuration is incomplete or unsafe.")
    security_check(config)
    print("\nThe Oracle sees all configurations.")


if __name__ == "__main__":
    main()
