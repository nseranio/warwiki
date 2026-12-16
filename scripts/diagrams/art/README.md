# Illustrated figures

Each figure in `scenes/<id>.svg` is drawn by a Python script on credited open-license artwork, or painted by hand where no open art fits the view. `node scripts/diagrams/art-scenes.js [id...]` adds the source record from `src/data/figures.json` (including `artCredit`) and writes `static/img/diagrams/<id>.svg`.

- `aast-renal.py`, `aus-components.py`: kidney injury scale and AMS 800 (base art in this folder).
- `src/<group>/<id>.py`: the other 18. They import `src/wstyle.py` or a group helper and write `<id>.svg` beside themselves; copy that to `scenes/`. Some read base art kept outside the repo (OpenStax, Servier, Geneva, Kelly 1906 originals); the credit and source URL for each is in the figure's registry entry.
- `src/<group>/<id>.json`: caption, view and credit.
