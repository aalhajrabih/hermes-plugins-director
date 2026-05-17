#!/data/data/com.termux/files/usr/bin/bash
# Daily Hermes Plugin Discovery + Auto Push
# Run from cron job

REPO="/data/data/com.termux/files/home/workspace/hermes-plugins-directory"
cd "$REPO" || exit 1

# Run discovery
python3 update.py > /tmp/hermes-plugin-update.log 2>&1

# Check if there are changes
if git diff --quiet plugins.json; then
    echo "No changes to commit." >> /tmp/hermes-plugin-update.log
else
    # Add, commit, push
    git add plugins.json
    COUNT=$(python3 -c "import json; print(len(json.load(open('plugins.json'))))")
    git commit -m "📦 Daily update: $COUNT plugins [$(date +%Y-%m-%d)]"
    git pull --rebase origin main 2>/dev/null
    git push origin main 2>/dev/null
    echo "Pushed: $COUNT plugins" >> /tmp/hermes-plugin-update.log
fi
