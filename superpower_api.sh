#!/bin/bash
#
# Superpower Health API Shell Client
#
# Usage:
#   ./superpower_api.sh <command> [args]
#
# Commands:
#   me          - Get your user profile
#   files       - List all your files (lab orders, results)
#   chats       - List all chat conversations
#   chat <id>   - Get messages from a specific chat
#
# Environment:
#   SUPERPOWER_SESSION - Your session cookie value (required)
#

set -e

API_BASE="https://api.superpower.com"
SESSION="${SUPERPOWER_SESSION:-f159fb56-f370-4d6c-ab1e-ccee52f59e2a}"

api_get() {
    curl -s "$API_BASE$1" \
        --cookie "superpower-session=$SESSION" \
        -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)" \
        -H "Origin: https://app.superpower.com"
}

case "${1:-help}" in
    me)
        api_get "/auth/me" | python3 -m json.tool
        ;;
    files)
        api_get "/files" | python3 -c "
import json, sys
data = json.load(sys.stdin)
for f in data.get('files', []):
    print(f\"\n{f['name']}\")
    print(f\"  ID: {f['id']}\")
    print(f\"  Uploaded: {f['uploadedAt']}\")
"
        ;;
    chats)
        api_get "/chat/history" | python3 -c "
import json, sys
data = json.load(sys.stdin)
for chat in data:
    print(f\"\n{chat['title']}\")
    print(f\"  ID: {chat['id']}\")
    print(f\"  Created: {chat['createdAt']}\")
"
        ;;
    chat)
        if [ -z "$2" ]; then
            echo "Usage: $0 chat <chat_id>"
            exit 1
        fi
        api_get "/chat/$2/messages" | python3 -c "
import json, sys
data = json.load(sys.stdin)
for msg in data:
    role = msg['role'].upper()
    print(f'\n[{role}]')
    for part in msg.get('parts', []):
        if part.get('type') == 'text':
            print(part.get('text', ''))
"
        ;;
    raw)
        # Raw endpoint access for debugging
        api_get "$2"
        ;;
    help|*)
        cat << 'EOF'
Superpower Health API Client

Commands:
  me          - Get your user profile
  files       - List all your files (lab orders, results)
  chats       - List all chat conversations
  chat <id>   - Get messages from a specific chat
  raw <path>  - Raw API call (e.g., raw /auth/me)

Environment:
  SUPERPOWER_SESSION - Your session cookie value

Example:
  export SUPERPOWER_SESSION="your-session-id"
  ./superpower_api.sh me
  ./superpower_api.sh chats
  ./superpower_api.sh chat 5bf0d553-97df-40f5-b06a-a757c30160bc
EOF
        ;;
esac
