#!/usr/bin/env bash
set -u
status=0
check() {
    printf '\n$'
    printf ' %q' "$@"
    printf '\n'
    "$@" || status=1
}
code_cli=code
if ! command -v code >/dev/null 2>&1 && [[ -x '/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code' ]]; then
    code_cli='/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code'
fi
check git --version
check "$code_cli" --version
check docker --version
check docker run --rm hello-world
exit "$status"
