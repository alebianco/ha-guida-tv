"""Copy Home Assistant's own package pins into pyproject.toml.

Home Assistant installs its dependencies under package_constraints.txt;
pip metadata alone lets a resolver pick newer versions, and the test
fixtures then break (habluetooth 10 has no util.recover_adapter, which
Home Assistant 2026.12.3's fixtures patch). After moving the
pytest-homeassistant pin:

    uv sync && uv run python scripts/ha_constraints.py && uv lock && uv sync
"""

from __future__ import annotations

import re
from pathlib import Path

import homeassistant
from homeassistant.const import __version__

BEGIN = "constraint-dependencies = [  # scripts/ha_constraints.py\n"
END = "]  # end of Home Assistant's pins\n"

source = Path(homeassistant.__file__).with_name("package_constraints.txt")
pins = sorted(
    {m[0] for line in source.read_text().splitlines() if (m := re.match(r"^[A-Za-z0-9_.\-]+(\[[^\]]+\])?==[^\s;#]+", line.strip()))},
    key=str.lower,
)
block = BEGIN + "".join(f'    "{re.sub(r"\[[^\]]+\]", "", p)}",\n' for p in pins) + END
pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
text = pyproject.read_text()
if BEGIN in text:
    text = text[: text.index(BEGIN)] + block + text[text.index(END) + len(END) :]
else:
    text = text.replace("[tool.uv]\n", "[tool.uv]\n" + block, 1)
pyproject.write_text(text)
print(f"{len(pins)} pins from Home Assistant {__version__}")
