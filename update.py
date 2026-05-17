#!/data/data/com.termux/files/usr/bin/python3
"""
Daily Hermes Plugin Discovery Script
Searches GitHub API for new Hermes Agent plugins and adds them to plugins.json.
Designed to run as a cron job or standalone.
"""

import json
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PLUGINS_FILE = os.path.join(SCRIPT_DIR, "plugins.json")

# GitHub API search queries
SEARCH_QUERIES = [
    "hermes-agent+plugin+in:name,description",
    "hermes-plugin+topic:hermes+in:name,description",
    "hermes-agent+plugin+in:readme",
]

CATEGORY_KEYWORDS = {
    "memory": ["memory", "memor", "recall", "context", "vector", "qdrant", "lancedb", "sqlite-vec", "graph", "knowledge"],
    "dev": ["code", "dev", "dispatch", "opencode", "planning", "plan", "template", "worktree", "cluster"],
    "web": ["search", "scrap", "crawl", "web", "brave", "extract", "browser"],
    "dashboard": ["dashboard", "ui", "workspace", "sprites", "waifu", "inspect"],
    "observability": ["observ", "trace", "log", "monitor", "accounting", "grafana", "sign", "cron"],
    "platform": ["telegram", "discord", "slack", "whatsapp", "qq", "kimi", "feshu", "pushover", "voice"],
    "agent": ["think", "dream", "evol", "conscious", "subconscious", "autopilot", "orchestrat", "routing"],
    "social": ["tweet", "twitter", "social", "xquik"],
    "crypto": ["crypto", "wallet", "dex", "staking", "token", "chain"],
    "model": ["model", "router", "llm", "provider", "reasoning"],
    "utility": ["weather", "calculat", "computer-use", "notify", "guard", "skills", "goal"],
    "context": ["context", "prune", "compress", "lcm"],
}


def load_plugins():
    if os.path.exists(PLUGINS_FILE):
        with open(PLUGINS_FILE, "r") as f:
            return json.load(f)
    return []


def save_plugins(plugins):
    plugins.sort(key=lambda x: x["stars"], reverse=True)
    with open(PLUGINS_FILE, "w") as f:
        json.dump(plugins, f, ensure_ascii=False, indent=2)


def classify_plugin(name, description):
    """Auto-classify a plugin based on name and description keywords."""
    text = (name + " " + (description or "")).lower()
    scores = {}
    for cat, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            scores[cat] = score
    if scores:
        return max(scores, key=scores.get)
    return "utility"


def search_github():
    """Search GitHub for new plugins using multiple queries."""
    import subprocess

    existing_names = {p["full_name"].lower() for p in load_plugins()}

    new_plugins = []

    for query in SEARCH_QUERIES:
        print(f"  Searching: {query}")
        url = f"https://api.github.com/search/repositories?q={query}&sort=stars&order=desc&per_page=30"
        try:
            result = subprocess.run(
                ["curl", "-s", url],
                capture_output=True, text=True, timeout=30
            )
            data = json.loads(result.stdout)
            if "items" not in data:
                print(f"    Rate limited or error: {data.get('message', 'unknown')}")
                continue

            for item in data["items"]:
                full_name = item["full_name"]
                if full_name.lower() in existing_names:
                    continue
                if full_name.lower() == "nousresearch/hermes-agent":
                    continue

                stars = item["stargazers_count"]
                description = item.get("description") or ""
                name = item["name"]

                cat = classify_plugin(name, description)

                plugin = {
                    "name": name,
                    "full_name": full_name,
                    "stars": stars,
                    "category": cat,
                    "description_en": description[:200],
                    "description_ar": description[:200],  # Auto-arabic would need translation
                    "url": item["html_url"],
                    "install": f"hermes plugins install {full_name}",
                }

                new_plugins.append(plugin)
                existing_names.add(full_name.lower())
                print(f"    + {full_name} ({cat}) ⭐{stars}")

        except Exception as e:
            print(f"    Error: {e}")

        time.sleep(2)  # Rate limit avoidance

    return new_plugins


def main():
    print("=" * 50)
    print("Hermes Plugin Discovery - Daily Update")
    print(f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    plugins = load_plugins()
    print(f"Current plugins: {len(plugins)}")

    new_plugins = search_github()

    if new_plugins:
        print(f"\nFound {len(new_plugins)} new plugins!")
        plugins.extend(new_plugins)
        save_plugins(plugins)
        print(f"Total plugins: {len(plugins)}")
        
        # Generate summary for commit
        print("\n--- NEW PLUGINS SUMMARY ---")
        for p in new_plugins:
            print(f"  ⭐{p['stars']:>6d}  {p['full_name']}  [{p['category']}]")
        print("--- END SUMMARY ---")
    else:
        print("\nNo new plugins found.")

    print("Done.")


if __name__ == "__main__":
    main()
