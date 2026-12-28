#!/bin/sh
# The same calls to the Rust hero_business and to this one: from an empty store, and on the demo company in a file of Rust, and in one of Blood.
set -e
cd "$(dirname "$0")"
(cd judge && CARGO_TARGET_DIR=$(lab builder target-dir) cargo build --release --quiet)
./compare.py "$@"
./compare.py --demo "$@"
./compare.py --back "$@"
