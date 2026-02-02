#!/usr/bin/env python3
"""
Superpower Health API Client

This script provides authenticated access to your Superpower Health data
using session cookies exported from the Chrome extension.

Usage:
    export SUPERPOWER_COOKIES="superpower-session=YOUR_SESSION_ID"
    python superpower_api.py [command]

Commands:
    me          - Get your user profile
    files       - List all your files (lab orders, results)
    chats       - List all chat conversations
    chat <id>   - Get messages from a specific chat
    biomarkers  - Extract biomarker values from chat history
"""

import os
import sys
import json
import re
import requests
from typing import Optional, Dict, List, Any

API_BASE = "https://api.superpower.com"

class SuperpowerClient:
    def __init__(self, session_cookie: str):
        self.session = requests.Session()
        self.session.cookies.set("superpower-session", session_cookie)
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Origin": "https://app.superpower.com",
            "Referer": "https://app.superpower.com/"
        })

    def get(self, endpoint: str) -> Dict[str, Any]:
        """Make authenticated GET request to API"""
        url = f"{API_BASE}{endpoint}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def get_me(self) -> Dict[str, Any]:
        """Get current user profile"""
        return self.get("/auth/me")

    def get_files(self) -> List[Dict[str, Any]]:
        """Get all user files (lab orders, results, etc)"""
        data = self.get("/files")
        return data.get("files", [])

    def get_chat_history(self) -> List[Dict[str, Any]]:
        """Get list of all chat conversations"""
        return self.get("/chat/history")

    def get_chat_messages(self, chat_id: str) -> List[Dict[str, Any]]:
        """Get messages from a specific chat conversation"""
        return self.get(f"/chat/{chat_id}/messages")

    def get_chat_info(self, chat_id: str) -> Dict[str, Any]:
        """Get metadata about a specific chat"""
        return self.get(f"/chat/{chat_id}")

    def extract_biomarkers_from_chats(self) -> Dict[str, Dict[str, Any]]:
        """
        Extract biomarker values mentioned in chat conversations.
        Returns a dict mapping biomarker names to their values.
        """
        biomarkers = {}

        # Common biomarker patterns to search for
        patterns = [
            (r"total testosterone[^\d]*(\d+\.?\d*)\s*(ng/dL|ng/dl)", "Total Testosterone", "ng/dL"),
            (r"free testosterone[^\d]*(\d+\.?\d*)\s*(pg/mL|pg/ml)", "Free Testosterone", "pg/mL"),
            (r"vitamin D[^\d]*(\d+\.?\d*)\s*(ng/mL|ng/ml)", "Vitamin D", "ng/mL"),
            (r"TSH[^\d]*(\d+\.?\d*)\s*(uIU/mL|mIU/L)", "TSH", "uIU/mL"),
            (r"fasting insulin[^\d]*(\d+\.?\d*)\s*(µIU/mL|uIU/mL)", "Fasting Insulin", "µIU/mL"),
            (r"Lp\(a\)[^\d]*(\d+\.?\d*)\s*(nmol/L)", "Lipoprotein(a)", "nmol/L"),
            (r"ferritin[^\d]*(\d+\.?\d*)\s*(ng/mL)", "Ferritin", "ng/mL"),
            (r"glucose[^\d]*(\d+\.?\d*)\s*(mg/dL)", "Fasting Glucose", "mg/dL"),
            (r"LDL[^\d]*(\d+\.?\d*)\s*(mg/dL)", "LDL Cholesterol", "mg/dL"),
            (r"HDL[^\d]*(\d+\.?\d*)\s*(mg/dL)", "HDL Cholesterol", "mg/dL"),
            (r"triglycerides[^\d]*(\d+\.?\d*)\s*(mg/dL)", "Triglycerides", "mg/dL"),
            (r"A1c[^\d]*(\d+\.?\d*)\s*%", "HbA1c", "%"),
            (r"CRP[^\d]*(\d+\.?\d*)\s*(mg/L)", "CRP", "mg/L"),
        ]

        chats = self.get_chat_history()

        for chat in chats:
            try:
                messages = self.get_chat_messages(chat["id"])
                for msg in messages:
                    if msg["role"] == "assistant":
                        for part in msg.get("parts", []):
                            if part.get("type") == "text":
                                text = part.get("text", "")
                                for pattern, name, unit in patterns:
                                    match = re.search(pattern, text, re.IGNORECASE)
                                    if match:
                                        value = float(match.group(1))
                                        if name not in biomarkers:
                                            biomarkers[name] = {
                                                "value": value,
                                                "unit": unit,
                                                "source_chat": chat["title"]
                                            }
            except Exception as e:
                print(f"Error processing chat {chat.get('id')}: {e}", file=sys.stderr)

        return biomarkers


def main():
    # Get session cookie from environment or command line
    cookie = os.environ.get("SUPERPOWER_COOKIES", "")

    # Parse cookie if it's in "key=value" format
    if "superpower-session=" in cookie:
        match = re.search(r"superpower-session=([^;]+)", cookie)
        if match:
            cookie = match.group(1)

    if not cookie:
        print("Error: No session cookie provided.")
        print("Set SUPERPOWER_COOKIES environment variable or use --cookie flag")
        print("\nUsage: SUPERPOWER_COOKIES='your-session-id' python superpower_api.py me")
        sys.exit(1)

    client = SuperpowerClient(cookie)

    command = sys.argv[1] if len(sys.argv) > 1 else "help"

    if command == "me":
        data = client.get_me()
        print(json.dumps(data, indent=2))

    elif command == "files":
        files = client.get_files()
        for f in files:
            print(f"\n{f['name']}")
            print(f"  ID: {f['id']}")
            print(f"  Uploaded: {f['uploadedAt']}")
            print(f"  URL: {f['presignedUrl'][:80]}...")

    elif command == "chats":
        chats = client.get_chat_history()
        for chat in chats:
            print(f"\n{chat['title']}")
            print(f"  ID: {chat['id']}")
            print(f"  Created: {chat['createdAt']}")

    elif command == "chat" and len(sys.argv) > 2:
        chat_id = sys.argv[2]
        messages = client.get_chat_messages(chat_id)
        for msg in messages:
            role = msg["role"].upper()
            print(f"\n[{role}]")
            for part in msg.get("parts", []):
                if part.get("type") == "text":
                    print(part.get("text", ""))

    elif command == "biomarkers":
        print("Extracting biomarkers from chat history...")
        biomarkers = client.extract_biomarkers_from_chats()
        print(f"\nFound {len(biomarkers)} biomarkers:\n")
        for name, data in sorted(biomarkers.items()):
            print(f"{name}: {data['value']} {data['unit']}")
            print(f"  Source: {data['source_chat']}")

    else:
        print(__doc__)


if __name__ == "__main__":
    main()
