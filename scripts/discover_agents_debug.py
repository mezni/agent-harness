import sys
from pathlib import Path

# Add project root to path so `app.*` imports work regardless of CWD
inserted_path = str(Path(__file__).resolve().parent.parent / "app")
print(f"DEBUG: inserting path: {inserted_path}", file=sys.stderr)
print(f"DEBUG: path exists: {Path(inserted_path).exists()}", file=sys.stderr)
sys.path.insert(0, inserted_path)

print(f"DEBUG: sys.path[0] = {sys.path[0]}", file=sys.stderr)

from app.platform.agent_registry import AgentRegistry

print("Import succeeded!", file=sys.stderr)
