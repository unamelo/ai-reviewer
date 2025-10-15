from __future__ import annotations

import os
import time

import sys
from pathlib import Path as _Path

# Ensure repo root on sys.path for direct execution
_ROOT = _Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from services.config import get_settings
from services.findings.loader import findings_loader_for_orchestrator
from services.orchestrator import Orchestrator
from services.publisher.factory import get_publisher
from services.webhook_listener import get_queue


def main() -> None:
    settings = get_settings()
    queue = get_queue()
    publisher = get_publisher(settings.publisher if settings.publisher in ("stub", "api") else "stub")
    orch = Orchestrator(queue=queue, publisher=publisher, findings_loader=findings_loader_for_orchestrator)

    print("Worker started. Press Ctrl+C to stop.")
    print(f"Publisher: {settings.publisher}")
    try:
        while True:
            processed = orch.process_once()
            if not processed:
                time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nWorker stopped.")


if __name__ == "__main__":
    main()
