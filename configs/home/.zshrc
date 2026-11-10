# Modular zsh config
ZSH_CONFIG_DIR="$HOME/.config/zsh"

if [[ -d "$ZSH_CONFIG_DIR" ]]; then
  source "$ZSH_CONFIG_DIR/exports.zsh"
  source "$ZSH_CONFIG_DIR/options.zsh"
  source "$ZSH_CONFIG_DIR/aliases.zsh"
fi

# Run fastfetch if interactive
if [[ -o interactive ]] && command -v fastfetch >/dev/null 2>&1; then
  fastfetch
fi

# pnpm
export PNPM_HOME="$HOME/.local/share/pnpm"
case ":$PATH:" in
  *":$PNPM_HOME:"*) ;;
  *) export PATH="$PNPM_HOME:$PATH" ;;
esac
# pnpm end

export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"  # This loads nvm
if [[ -s "$NVM_DIR/bash_completion" ]]; then
  autoload -Uz bashcompinit && bashcompinit
  source "$NVM_DIR/bash_completion"
fi

# Claude Code routing via OmniRoute
export CLAUDE_CONFIG_DIR="$HOME/.claude-omniroute"
export ANTHROPIC_BASE_URL="http://localhost:20128/v1"
export ANTHROPIC_API_KEY=""
export ANTHROPIC_MODEL="static-best-coding[1m]"
# export ANTHROPIC_MODEL="auto/coding[1m]"


# >>> grok installer >>>
export PATH="$HOME/.grok/bin:$PATH"
# <<< grok installer <<<

# Composio CLI
export PATH="$HOME/.local/bin:$PATH"

# proto
export PROTO_HOME="$HOME/.proto";
export PATH="$PROTO_HOME/shims:$PROTO_HOME/bin:$PATH";

# Machine-local credentials stay outside the repository.
[[ ! -r "$HOME/.local/share/dotfiles/private-env.zsh" ]] || source "$HOME/.local/share/dotfiles/private-env.zsh"

# Register tool completions before compinit; syntax highlighting loads last.
[[ ! -d "$HOME/.grok/completions/zsh" ]] || fpath=("$HOME/.grok/completions/zsh" $fpath)
[[ ! -r "$ZSH_CONFIG_DIR/plugins.zsh" ]] || source "$ZSH_CONFIG_DIR/plugins.zsh"


# Added by Antigravity CLI installer
export PATH="/home/lahbib/.local/bin:$PATH"
