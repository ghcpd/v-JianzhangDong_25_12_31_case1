import os
import sys

# ensure top-level package is importable when running from project root
sys.path.append(os.getcwd())
from app.main import main

if __name__ == "__main__":
    main()
