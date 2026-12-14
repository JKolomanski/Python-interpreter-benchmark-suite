#!/usr/bin/env bash
set -eu
cd "$(dirname "$(realpath "$0")")/.."
exec python3 -m runners.suite "$@"
