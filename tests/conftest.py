import sys
from pathlib import Path


# Ensure repo root is on sys.path so `import contracts` works
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

