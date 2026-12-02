Output tvijor-demo.gif
Set Shell bash
Set Width 1160
Set Height 540
Set FontSize 19
Set Padding 24
Set TypingSpeed 34ms

Hide
Type "demo_dir=$(mktemp -d); clear"
Enter
Sleep 500ms
Show
Type "# Tvijor · synthetic local demo"
Enter
Sleep 2300ms
Type "python3 landing/demo.py sessions"
Enter
Sleep 2600ms
Type "python3 landing/demo.py sessions --agent claude-code"
Enter
Sleep 2350ms
Type `python3 landing/demo.py export demo-a --agent claude-code --output "$demo_dir/session.jsonl"`
Enter
Sleep 2350ms
Type `stat -c "%a %n" "$demo_dir/session.jsonl"`
Enter
Sleep 2400ms
Type "# Shipped: list and export"
Enter
Type "# Planned: search, review and run ledger"
Enter
Sleep 3200ms
