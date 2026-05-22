#!/bin/bash
# Fallback AI provider switcher for Boss System
# When Claude is rate limited, use Gemini CLI, ChatGPT, or configure MCP for alternatives

set -e

echo "========================================"
echo "  Boss System — AI Provider Fallback"
echo "========================================"
echo ""

# Check Claude status
if [ -d ~/.claude ]; then
    echo "✓ Claude.ai configuration found at ~/.claude/"
    echo "  Status: Check if Claude.ai is rate limited on your browser"
    echo ""
else
    echo "⚠️  Claude.ai not configured. Set up via https://claude.ai"
    echo ""
fi

echo "AVAILABLE FALLBACK OPTIONS:"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1️⃣  GEMINI CLI (Free, No Limits)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "   Command: gemini"
echo "   Usage:   echo 'Your prompt here' | gemini"
echo "   Status:  Already installed via npm"
echo ""
if command -v gemini &> /dev/null; then
    echo "   ✓ gemini command is available"
else
    echo "   ⚠️  gemini not found. Install: npm install -g gemini-cli"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "2️⃣  ChatGPT PLUS (Paid, But Unlimited During Session)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "   Open:    https://chat.openai.com"
echo "   Setup:   Add MCP connection (see below)"
echo "   Status:  You have Plus subscription"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "3️⃣  MCP SERVER CONFIGURATION"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "   Both Claude.ai and ChatGPT can connect to:"
echo ""
echo "   MCP Server URL: http://100.88.189.53:8002/mcp"
echo ""
echo "   To add to ChatGPT:"
echo "   1. Go to chat.openai.com"
echo "   2. Settings → MCP Connections"
echo "   3. Add: http://100.88.189.53:8002/mcp"
echo "   4. Use tools: run_task, run_mission, scan_project, etc."
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "QUICK NEXT STEPS:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Option A (Fastest): Use Gemini CLI"
echo "  $ gemini 'Your task description'"
echo ""
echo "Option B (Full Power): Use ChatGPT with MCP"
echo "  1. Open https://chat.openai.com"
echo "  2. Add MCP server: http://100.88.189.53:8002/mcp"
echo "  3. Use tools as normal"
echo ""
echo "Option C: Wait for Claude rate limit to reset"
echo "  Rate limits typically reset after 1 hour"
echo ""
