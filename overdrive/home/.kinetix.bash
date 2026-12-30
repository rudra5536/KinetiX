# KX apps begin
if [[ $- == *i* && -n ${DISPLAY-} && ${TERM-} != dumb ]]; then
  kx() {
    local project="$HOME"
    case "${1:-home}" in
      home) builtin cd -- "$project" ;;
      gaming) builtin cd -- "$project/Games" ;;
      files) thunar "$PWD" >/dev/null 2>&1 & ;;
      *) printf '%s\n' 'kx  ·  home | gaming | files' ;;
    esac
  }
  __kx_status() { local code=$?; if ((code)); then printf '× %d  ' "$code"; fi; }
  PS1='\[\e[38;2;255;113;126m\]$(__kx_status)\[\e[1;38;2;198;255;0m\]KX\[\e[0;38;2;122;143;161m\]  /  \[\e[38;2;225;234;243m\]\w\[\e[0m\]\n\[\e[1;38;2;198;255;0m\]❯\[\e[0m\] '
fi
# KX apps end

if [[ $- == *i* && -n ${DISPLAY-} ]]; then
 /usr/bin/python3 "$HOME/.local/share/kinetix/control/keyboard.py" --auto 2>/dev/null || :
 kx-center() { /usr/bin/python3 "$HOME/.local/share/kinetix/control/control.py" & }
 kx-game() { /usr/bin/python3 "$HOME/.local/share/kinetix/control/control.py" --game & }
 kx-play() { /usr/bin/python3 "$HOME/.local/share/kinetix/control/engine.py" "$@"; }
fi
