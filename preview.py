import base64
from pathlib import Path

from package_panel import paint
from scene_contract import validate
from layout import colors, expanded, layout, wave


def render(path, nodes, width, height, **values):
    frame = paint(nodes, dict(settings=dict(colors, **values)), width, height, colors["background"])
    Path(path).write_bytes(base64.b64decode(frame["png"]))


validate(layout)
labels = ["[+] Reactions", "Applause", "Drum roll", "Victory", "Laugh", "Doorbell", "Rewind", ""]
render("preview.png", expanded(), 1380, 230, audioGroup="All sounds", audioPage="1 / 3", **{f"pad{i+1}": v for i, v in enumerate(labels)})
render("icon.png", wave(), 256, 256)
