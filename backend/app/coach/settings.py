from pathlib import Path

import yaml

ROOT = Path(__file__).parent
RULES = yaml.safe_load((ROOT / "rules.yaml").read_text(encoding="utf-8"))
