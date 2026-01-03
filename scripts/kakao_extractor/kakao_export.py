#!/usr/bin/env python3
"""
KakaoTalk Message Exporter
Uses UI automation to export messages from KakaoTalk Mac app.
"""
import subprocess
import time
import os
from pathlib import Path
from datetime import datetime


def run_applescript(script: str) -> str:
    """Run AppleScript and return output."""
    result = subprocess.run(
        ['osascript', '-e', script],
        capture_output=True, text=True
    )
    return result.stdout.strip()


def is_kakaotalk_running() -> bool:
    """Check if KakaoTalk is running."""
    result = subprocess.run(
        ['pgrep', '-x', 'KakaoTalk'],
        capture_output=True
    )
    return result.returncode == 0


def launch_kakaotalk():
    """Launch KakaoTalk if not running."""
    if not is_kakaotalk_running():
        print("Launching KakaoTalk...")
        subprocess.run(['open', '-a', 'KakaoTalk'])
        time.sleep(3)
    else:
        print("KakaoTalk is already running")


def get_chat_list() -> list:
    """Get list of chat rooms using AppleScript."""
    script = '''
    tell application "System Events"
        tell process "KakaoTalk"
            set windowList to name of every window
            return windowList as string
        end tell
    end tell
    '''
    result = run_applescript(script)
    return result.split(", ") if result else []


def export_current_chat(output_dir: Path) -> Path:
    """
    Export current chat using keyboard shortcuts.
    Returns path to exported file.
    """
    import pyautogui

    # Ensure KakaoTalk is frontmost
    script = '''
    tell application "KakaoTalk" to activate
    delay 0.5
    '''
    run_applescript(script)
    time.sleep(0.5)

    # Open chat settings menu (Cmd+I or click gear icon)
    # Then navigate to export option

    # Method 1: Try keyboard shortcut for chat info
    pyautogui.hotkey('command', 'i')
    time.sleep(0.5)

    # Look for Export/Save option and click it
    # This varies by KakaoTalk version

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"kakao_export_{timestamp}.txt"

    return output_file


def parse_kakao_export(file_path: Path) -> list:
    """
    Parse KakaoTalk exported text file.
    Returns list of message dicts.
    """
    messages = []

    if not file_path.exists():
        return messages

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # KakaoTalk export format varies, but typically:
    # [Name] [Time]
    # Message content

    # Or: Date, Sender, Message format

    lines = content.split('\n')
    current_msg = None

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Try to parse as message header
        # Format varies by language/version
        if ',' in line and len(line.split(',')) >= 3:
            parts = line.split(',', 2)
            if len(parts) == 3:
                messages.append({
                    'date': parts[0].strip(),
                    'sender': parts[1].strip(),
                    'message': parts[2].strip()
                })
        else:
            # Continuation of previous message
            if messages:
                messages[-1]['message'] += '\n' + line

    return messages


def main():
    print("=" * 60)
    print("KakaoTalk Message Exporter")
    print("=" * 60)

    # Check accessibility permissions
    print("\nChecking system permissions...")
    script = '''
    tell application "System Events"
        return UI elements enabled
    end tell
    '''
    ui_enabled = run_applescript(script)

    if ui_enabled.lower() != 'true':
        print("\n[ERROR] Accessibility permissions required!")
        print("Go to: System Preferences > Privacy & Security > Accessibility")
        print("Add Terminal (or your IDE) to the allowed apps.")
        return

    print("Accessibility permissions OK")

    # Launch KakaoTalk
    launch_kakaotalk()

    # Get chat windows
    print("\nActive windows:")
    windows = get_chat_list()
    for w in windows:
        print(f"  - {w}")

    print("\n[INFO] To export a chat:")
    print("1. Open the chat you want to export in KakaoTalk")
    print("2. Click the menu icon (three lines) in the chat")
    print("3. Select 'Export Chat' or 'Save Chat'")
    print("4. Choose save location")
    print("\nThe exported .txt file can then be parsed with this tool.")

    # Check for existing exports
    export_dir = Path.home() / "Downloads"
    kakao_files = list(export_dir.glob("KakaoTalk*.txt")) + list(export_dir.glob("*카카오톡*.txt"))

    if kakao_files:
        print(f"\nFound {len(kakao_files)} existing KakaoTalk export(s):")
        for f in kakao_files[:5]:
            print(f"  - {f.name}")

        latest = max(kakao_files, key=lambda x: x.stat().st_mtime)
        print(f"\nParsing latest export: {latest.name}")

        messages = parse_kakao_export(latest)
        print(f"Found {len(messages)} messages")

        if messages:
            print("\nSample messages:")
            for msg in messages[:5]:
                print(f"  [{msg.get('sender', 'Unknown')}]: {msg.get('message', '')[:50]}...")


if __name__ == "__main__":
    main()
