import sys
from pathlib import Path

# Add project root to path so `app.*` imports work regardless of CWD
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

print("sys.path[0]:", sys.path[0])
print("app in path:", "app" in sys.path)

from app.platform.agent_registry import AgentRegistry

print("Import succeeded!")
