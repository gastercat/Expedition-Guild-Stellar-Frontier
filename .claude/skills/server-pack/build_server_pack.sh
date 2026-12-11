#!/usr/bin/env bash
# Build a ready-to-run EG:SF dedicated server folder and zip it.
#
# 1. Runs scripts/ci/server_smoke_test.sh into a staging directory: installs
#    Forge, installs the server-side mods and overrides with packwiz-installer
#    (-s server), starts the server once and checks for crashes and KubeJS
#    errors. A pack that fails the smoke test is never zipped.
# 2. Removes everything the test run created that a real server should not
#    inherit (world, logs, player lists, local mod state, installer leftovers).
# 3. Writes server.properties for a multiplayer test, sets the heap, leaves
#    eula.txt unaccepted, and zips the folder next to the repo.
#
# The zip contains Forge libraries and every server-side mod jar, so the host
# does not download anything. It is for the project maintainer's own test
# server only; do not upload it anywhere public.
#
# Usage:
#   bash .claude/skills/server-pack/build_server_pack.sh [output-dir]
#
# Environment variables (all optional):
#   JAVA               Java 17 binary (default: Prism's java-runtime-gamma)
#   PACKWIZ_PORT       port for packwiz serve (default: 8765)
#   SERVER_MEMORY      -Xmx written to user_jvm_args.txt (default: 6G)
#   MOTD               server list message (default: EG:SF <short-sha>)
#   VANILLA_SERVER_JAR a verified vanilla server.jar, for when the Forge
#                      installer keeps failing to download it
#   STAGE_DIR          staging directory (default: $TMPDIR/egsf-server-pack)

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
OUT_DIR="${1:-$REPO_DIR}"
JAVA="${JAVA:-$HOME/Library/Application Support/PrismLauncher/java/java-runtime-gamma/bin/java}"
PACKWIZ_PORT="${PACKWIZ_PORT:-8765}"
SERVER_MEMORY="${SERVER_MEMORY:-6G}"
STAGE_DIR="${STAGE_DIR:-${TMPDIR:-/tmp}/egsf-server-pack}"

log() { printf '[server-pack] %s\n' "$*"; }
fail() { printf '[server-pack] FAIL: %s\n' "$*" >&2; exit 1; }

cd "$REPO_DIR"
[[ -z "$(git status --porcelain)" ]] || fail "working tree has uncommitted changes; build from a clean commit"
SHA="$(git rev-parse --short HEAD)"
MOTD="${MOTD:-EG:SF $SHA}"
NAME="EGSF-server-$SHA"
ZIP="$OUT_DIR/$NAME.zip"

log "Commit $(git rev-parse HEAD)"
log "Staging in $STAGE_DIR"

# 1. Install and smoke test
SMOKE_ARGS=(env WORK_DIR="$STAGE_DIR" JAVA="$JAVA" PACKWIZ_PORT="$PACKWIZ_PORT")
[[ -n "${VANILLA_SERVER_JAR:-}" ]] && SMOKE_ARGS+=(VANILLA_SERVER_JAR="$VANILLA_SERVER_JAR")
"${SMOKE_ARGS[@]}" bash "$REPO_DIR/scripts/ci/server_smoke_test.sh" \
  || fail "smoke test failed; see $STAGE_DIR/server.out"

# 2. Drop state from the test run
cd "$STAGE_DIR"
rm -rf world logs crash-reports local modernfix
rm -f server.out console.in kubejs-errors.txt forge-installer.out \
  forge-*-installer.jar.log packwiz-installer.jar packwiz-installer.out \
  packwiz-serve.out packwiz.json usercache.json ops.json whitelist.json \
  banned-ips.json banned-players.json enigmatic_persistence.dat \
  rhino.local.properties

# 3. Server settings for a small multiplayer test
cat > server.properties <<EOF
motd=$MOTD
online-mode=true
allow-flight=true
difficulty=normal
spawn-protection=0
max-players=8
view-distance=10
simulation-distance=8
enable-command-block=false
EOF
# allow-flight: dragons, jetpacks and some mod movement get kicked as
# "flying" otherwise.

grep -v '^-Xmx' user_jvm_args.txt > user_jvm_args.tmp || true
echo "-Xmx$SERVER_MEMORY" >> user_jvm_args.tmp
mv user_jvm_args.tmp user_jvm_args.txt

cat > eula.txt <<'EOF'
# The person hosting this server must read https://aka.ms/MinecraftEULA
# and change the next line to eula=true before the first start.
eula=false
EOF

echo "$(git -C "$REPO_DIR" rev-parse HEAD)" > EGSF-COMMIT.txt
cp "$REPO_DIR/.claude/skills/server-pack/SERVER_README.txt" README-EGSF-SERVER.txt

# 4. Zip
cd "$(dirname "$STAGE_DIR")"
rm -rf "$NAME"
cp -R "$STAGE_DIR" "$NAME"
rm -f "$ZIP"
zip -qr "$ZIP" "$NAME"
rm -rf "$NAME"

MODS="$(find "$STAGE_DIR/mods" -name '*.jar' | wc -l | tr -d ' ')"
log "Server mods: $MODS"
log "Wrote $ZIP ($(du -h "$ZIP" | cut -f1))"
