import sys
from pathlib import Path

# Print debug info before the insert
print(f"DEBUG: __file__ = {__file__!r}", file=sys.__stderr__)
resolved = Path(__file__).resolve()
print(f"DEBUG: resolved __file__ = {resolved!r}", file=sys.__stderr__)
print(f"DEBUG: parent = {resolved.parent!r}", file=sys.__stderr__)
print(f"DEBUG: parent.parent = {resolved.parent.parent!r}", file=sys.__stderr__)
app_dir = resolved.parent.parent / "app"
print(f"DEBUG: app_dir = {app_dir!r}", file=sys.__stderr__)
print(f"DEBUG: app_dir exists = {app_dir.exists()!r}", file=sys.__stderr__)

# Insert the path
sys.path.insert(0, str(app_dir))
print(f"DEBUG: sys.path[0] after insert = {sys.path[0]!r}", file=sys.__stderr__)
