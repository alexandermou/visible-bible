#!/bin/sh
# Owner runs once: sh tools/setup_labels.sh  (needs gh auth)
python3 -I - <<'PY' | while IFS='|' read n c d; do gh label create "$n" --color "$c" --description "$d" --force; done
import re
for l in open('.github/labels.yml'):
    m=re.search(r'name: "([^"]+)", color: "([^"]+)", description: "([^"]+)"',l)
    if m: print('|'.join(m.groups()))
PY
