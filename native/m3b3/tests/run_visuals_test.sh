#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEST_DIR=$(mktemp -d "${TMPDIR:-/tmp}/baseps5-visuals.XXXXXX")
trap 'rm -rf "$TEST_DIR"' EXIT
"${CXX:-c++}" -std=c++17 -Wall -Wextra -Werror -O2 \
  -DVS_CONFIG_PATH="\"$TEST_DIR/visuals.cfg\"" \
  -DFG_DATA_DIR="\"$TEST_DIR/\"" \
  "$HERE/visuals_test.cpp" "$HERE/../fs_paths.cpp" \
  -Wl,--wrap=open,--wrap=fopen -o "$TEST_DIR/visuals-test"
"$TEST_DIR/visuals-test"
"${CXX:-c++}" -std=c++17 -Wall -Wextra -Werror -O2 -I "$HERE/.." \
  "$HERE/visual_launch_test.cpp" -o "$TEST_DIR/launch-test"
"$TEST_DIR/launch-test"
python3 "$HERE/visual_menu_test.py"
