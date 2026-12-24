#!/bin/sh
# Run inside a disposable container with a writable /workspace and /tmp.
set -eu
. /etc/os-release
test "$ID" = ubuntu && test "$VERSION_ID" = 24.04
test "$(id -u)" != 0
test "$PWD" = /workspace
mkdir -p "$HOME"
work=$(mktemp -d /workspace/check.XXXXXXXX)
cd "$work"

for tool in python python3 pip pip3 node nodejs npm npx bash git curl wget ssh \
    rsync sed awk grep rg jq tree file sqlite3 tar zip unzip gzip xz zstd \
    gcc g++ make cmake pkg-config; do
    command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done

echo "$PRETTY_NAME / $(uname -m)"
python --version
python -m pip --version
python -c 'import sys, ssl, sqlite3; assert sys.version_info[:2] == (3, 12)'
python -m venv .venv
.venv/bin/python -m pip check
node --version
npm --version
npx --version
node -e 'if (process.version !== "v" + process.env.NODE_VERSION) process.exit(1)'

mkdir sample
echo '{"name":"offline-test","version":"1.0.0","main":"index.js"}' > sample/package.json
echo 'module.exports = 42' > sample/index.js
echo '{"private":true}' > package.json
npm install --offline --ignore-scripts --no-audit --no-fund ./sample
node -e 'if (require("offline-test") !== 42) process.exit(1)'

echo 'int main(void) { return 0; }' > check.c
gcc check.c -o check-c
g++ check.c -o check-cxx
./check-c
./check-cxx
echo '{"status":"ok"}' | jq -e '.status == "ok"' >/dev/null
test "$(sqlite3 :memory: 'select 6 * 7;')" = 42
tar -czf sample.tar.gz sample
tar -tzf sample.tar.gz | grep -q 'sample/package.json'
echo "Ubuntu sandbox smoke test passed"
