"""Inline sprites and photos into the single-file presentation (road-trip.html)."""
import base64, json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
a = root / "assets"
src = (root / "src" / "road-trip.src.html").read_text(encoding="utf-8")
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
out = (src.replace("%%WALK%%", b64(a / "kamel-walk.png"))
          .replace("%%FRONT%%", b64(a / "kamel-front.png"))
          .replace("%%WALKSTRIP%%", b64(a / "kamel-walk-strip.png"))
          .replace("%%POSESTRIP%%", b64(a / "kamel-pose-strip.png"))
          .replace("%%SPRITES%%", (a / "sprites.json").read_text()))
out = re.sub(r"%%PHOTO_(\w+)%%", lambda m: "data:image/webp;base64," + b64(a / "photos" / f"{m.group(1)}.webp"), out)
assert "%%" not in out, "unreplaced placeholder"
(root / "road-trip.html").write_text(out, encoding="utf-8")
print("wrote road-trip.html", len(out) // 1024, "KB")
