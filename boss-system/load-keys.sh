#!/bin/bash
# Boss System — Load all API keys from GNOME Keyring into environment
# Source this at shell startup: source ~/.config/boss-system/load-keys.sh
# Keys never touch disk — read from keyring into memory only

_get_key() {
    secret-tool lookup "$@" 2>/dev/null
}

# Gemini (Antigravity + OpenCode)
export GEMINI_API_KEY=$(_get_key service gemini-api username default)
export GOOGLE_API_KEY="$GEMINI_API_KEY"

# Groq (OpenCode fallback)
export GROQ_API_KEY=$(_get_key service groq username default)

# Brave Search
export BRAVE_API_KEY=$(_get_key application llmsession credential brave_api_key)

# NVIDIA NIM
export NVIDIA_API_KEY=$(_get_key service nvidia username default)

# Verify keys loaded
echo "🔑 Boss System keys loaded:"
[ -n "$GEMINI_API_KEY" ]  && echo "  ✅ Gemini"   || echo "  ❌ Gemini missing"
[ -n "$GROQ_API_KEY" ]    && echo "  ✅ Groq"     || echo "  ❌ Groq missing"
[ -n "$BRAVE_API_KEY" ]   && echo "  ✅ Brave"    || echo "  ❌ Brave missing"
[ -n "$NVIDIA_API_KEY" ]  && echo "  ✅ NVIDIA"   || echo "  ❌ NVIDIA missing"
