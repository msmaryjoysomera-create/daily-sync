#!/bin/zsh
# Makes a fresh "Sync Up sandbox" for EHL from today's build: a copy of the app
# with the live database address and key swapped out, the sandbox page built
# from it, the guides, all zipped. Usage: zsh sandbox/export.sh  (from the repo)
set -e
cd "$(dirname "$0")/.."
DAY=$(date +%Y-%m-%d)
PKG="$HOME/Sync-Up-Sandbox-$DAY"
rm -rf "$PKG" "$PKG.zip"
mkdir -p "$PKG/source/scripts"
git ls-files | grep -vE '^(\.gitignore|sandbox/|scripts/com\.columbiacabinets\.syncup-backup\.plist|scripts/make-test-page\.py)' | while read f; do
  mkdir -p "$PKG/source/$(dirname "$f")"; cp "$f" "$PKG/source/$f"
done
cp sandbox/make-sandbox.py "$PKG/source/scripts/"
cp sandbox/CLAUDE.md "$PKG/source/"
sed "s/December 17, 2026/$(date '+%B %-d, %Y')/; s/2026-12-17/$DAY/" "sandbox/START HERE.md" > "$PKG/START HERE.md"
sed -i '' "s/as it was on 2026-12-17/as it was on $DAY/" "$PKG/source/CLAUDE.md"
python3 - "$PKG/source" <<'PY'
import pathlib, re, sys
for p in pathlib.Path(sys.argv[1]).rglob('*'):
    if p.is_file() and p.suffix in ('.html', '.js', '.mjs', '.md', '.sql', '.json'):
        s = p.read_text()
        n = re.sub(r'https://[a-z0-9]{20}\.supabase\.co', 'https://sandbox.supabase.co', s)
        n = re.sub(r'eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', 'SANDBOX_ANON_KEY_NOT_REAL', n)
        n = n.replace('aighvqegtxgpvltwosmn', 'sandbox-project')
        if n != s: p.write_text(n)
PY
python3 "$PKG/source/scripts/make-sandbox.py"
if grep -rq 'aighvqegtxgpvltwosmn\|eyJhbGci' "$PKG"; then echo "Live address or key left in the sandbox; stopping." >&2; exit 1; fi
cd "$HOME" && zip -rq -X "$PKG.zip" "$(basename "$PKG")"
echo "Made $PKG.zip"
