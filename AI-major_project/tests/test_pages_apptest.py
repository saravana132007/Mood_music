import os
import sys
import time
from streamlit.testing.v1 import AppTest

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

pages = [
    "pages/discover.py",
    "pages/mood_discovery.py",
    "pages/playlist_builder.py",
    "pages/compare.py",
    "pages/artist_explorer.py",
    "pages/galaxy.py",
    "pages/clusters.py",
    "pages/eda.py",
    "pages/model_insights.py",
    "pages/dataset.py",
    "pages/project_tracker.py"
]

print("Starting AppTest validation across all 11 SoundScape pages...")
failures = []

for rel_page in pages:
    page_abs = os.path.join(project_root, rel_page)
    print(f"Testing {rel_page}...", end=" ", flush=True)
    t0 = time.time()
    try:
        at = AppTest.from_file(page_abs, default_timeout=35.0)
        at.run()
        if at.exception:
            print(f"FAILED (Exception: {at.exception})")
            failures.append((rel_page, str(at.exception)))
        else:
            print(f"PASSED ({time.time() - t0:.2f}s)")
    except Exception as e:
        print(f"ERROR ({e})")
        failures.append((rel_page, str(e)))

print("\n" + "="*50)
if failures:
    print(f"Total failures: {len(failures)}")
    for p, err in failures:
        print(f"  - {p}: {err}")
    sys.exit(1)
else:
    print("ALL 11 PAGES PASSED WITH ZERO EXCEPTIONS!")
    sys.exit(0)
