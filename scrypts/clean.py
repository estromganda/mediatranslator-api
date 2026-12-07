import shutil
from pathlib import Path

def main():
    for path in Path(".").rglob("__pycache__"):
        if path.is_dir():
            shutil.rmtree(path)

    print("Tous les __pycache__ ont été supprimés.")

if __name__ == "__main__":
    main()