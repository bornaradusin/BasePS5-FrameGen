#!/bin/bash
# Compatibility entry point; all data now share /data/ps5-lsfg.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec bash "$HERE/build-baseps5.sh"
