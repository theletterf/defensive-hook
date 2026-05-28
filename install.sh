#!/usr/bin/env bash
set -euo pipefail

HOOK_SCRIPT="$HOME/.claude/chewbacca_hook.py"
SOUNDS_DIR="$HOME/.claude/chewbacca"
SETTINGS="$HOME/.claude/settings.json"

echo "Installing chewbacca-hook..."

# Copy hook script
cp chewbacca_hook.py "$HOOK_SCRIPT"
echo "  Copied chewbacca_hook.py -> $HOOK_SCRIPT"

# Create sounds directory
mkdir -p "$SOUNDS_DIR"
echo "  Created sounds dir: $SOUNDS_DIR"

# Wire up the hook in settings.json
if [ ! -f "$SETTINGS" ]; then
  echo '{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"python3 ~/.claude/chewbacca_hook.py"}]}]}}' > "$SETTINGS"
  echo "  Created $SETTINGS with hook"
else
  # Check if already installed
  if grep -q "chewbacca_hook.py" "$SETTINGS"; then
    echo "  Hook already present in $SETTINGS, skipping"
  else
    python3 - "$SETTINGS" <<'EOF'
import json, sys

path = sys.argv[1]
with open(path) as f:
    cfg = json.load(f)

cfg.setdefault("hooks", {}).setdefault("Stop", [])

# Find or create a matcher-less Stop group
group = next((g for g in cfg["hooks"]["Stop"] if "matcher" not in g), None)
if group is None:
    group = {"hooks": []}
    cfg["hooks"]["Stop"].append(group)

group.setdefault("hooks", []).append({
    "type": "command",
    "command": "python3 ~/.claude/chewbacca_hook.py"
})

with open(path, "w") as f:
    json.dump(cfg, f, indent=2)
    f.write("\n")

print("  Updated", path)
EOF
  fi
fi

echo ""
echo "Done! Drop .mp3 / .wav / .aiff files into:"
echo "  $SOUNDS_DIR"
echo ""
echo "If the folder is empty, the fallback is: say -v Trinoids 'RRRAAAWWWRR'"
echo "Growls fire automatically after any reply to negative feedback."
