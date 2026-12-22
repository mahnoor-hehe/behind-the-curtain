"""
console - the text-based DSA Test Console (a developer tool).

One menu file per DSA file, e.g. dsa/array.py is tested by
console/array_menu.py (searching.py and sorting.py share
search_sort_menu.py). Each menu file has:
  run_..._menu()      - interactive menus with game-themed sample data
  run_checks(report)  - automatic PASS / FAIL self-checks
Also here: complexity_demo.py (the step-count races), game_checks.py
(self-checks for the game logic in game/) and rules_check.py (scans dsa/
for forbidden built-ins).

This folder is NOT part of the DSA library, so normal Python is allowed
here. Start it with:  python text_console.py
"""
