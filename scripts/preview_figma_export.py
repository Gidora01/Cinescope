"""Render the editable layer data for visual QA without browser automation."""

from pathlib import Path
import json
import re
from PIL import Image, ImageDraw, ImageOps, ImageFont
from export_figma import font

root = Path(__file__).resolve().parent.parent
export = root / "artifacts/frame-figma/figma_export"
out = root / "artifacts/qa/figma-preview"
out.mkdir(parents=True, exist_ok=True)
screens = json.loads((export / "screens.json").read_text(encoding="utf-8"))


def color(css):
    values = [float(v) for v in re.findall(r"[\d.]+", css)]
    return tuple(round(v) for v in values[:3]) + (
        round(values[3] * 255) if len(values) > 3 else 255,
    )


for screen in screens:
    image = Image.new("RGBA", (screen["width"], screen["height"]), "#121212")
    for l in screen["layers"]:
        x, y, w, h = (round(l[k]) for k in ["x", "y", "width", "height"])
        if l["type"] == "image":
            art = Image.open(export / "assets" / (l["asset"] + ".jpg")).convert("RGBA")
            art = ImageOps.fit(art, (w, h), method=Image.Resampling.LANCZOS)
            if l.get("radius"):
                mask = Image.new("L", (w, h), 0)
                ImageDraw.Draw(mask).rounded_rectangle(
                    (0, 0, w, h), radius=l["radius"], fill=255
                )
                art.putalpha(mask)
            image.alpha_composite(art, (x, y))
        elif l["type"] == "rect":
            overlay = Image.new("RGBA", image.size)
            draw = ImageDraw.Draw(overlay)
            draw.rounded_rectangle(
                (x, y, x + w, y + h),
                radius=l.get("radius", 0),
                fill=color(l["fill"]),
                outline=color(l["stroke"]) if l.get("stroke") else None,
                width=round(l.get("strokeWidth", 0)),
            )
            image = Image.alpha_composite(image, overlay)
        else:
            draw = ImageDraw.Draw(image)
            f = font(l["size"], l["weight"])
            for j, line in enumerate(l["text"].split("\n")):
                yy = y + j * l["lineHeight"]
                if l.get("letterSpacing") or re.search("[★↗←→●✓▾]", line):
                    xx = x
                    for c in line:
                        cf = (
                            ImageFont.truetype(
                                "C:/Windows/Fonts/seguisym.ttf", round(l["size"])
                            )
                            if c in "★↗←→●✓▾"
                            else f
                        )
                        draw.text(
                            (xx, yy), c, font=cf, fill=color(l["fill"]), anchor="lt"
                        )
                        xx += cf.getlength(c) + l["letterSpacing"]
                else:
                    draw.text((x, yy), line, font=f, fill=color(l["fill"]), anchor="lt")
    image.convert("RGB").save(
        out / (screen["slug"] + "-" + screen["viewport"] + ".png")
    )
for mode in ["desktop", "mobile"]:
    group = [s for s in screens if s["viewport"] == mode]
    sheet = Image.new("RGB", (1500, 1850), "#303030")
    draw = ImageDraw.Draw(sheet)
    for i, s in enumerate(group):
        im = Image.open(out / (s["slug"] + "-" + mode + ".png"))
        im.thumbnail((280, 790))
        xx = (i % 5) * 300 + (300 - im.width) // 2
        yy = (i // 5) * 925 + 55
        sheet.paste(im, (xx, yy))
        draw.text(
            ((i % 5) * 300 + 10, (i // 5) * 925 + 15),
            s["slug"],
            font=font(15),
            fill="white",
        )
    sheet.save(out / (mode + "-overview.jpg"), quality=90)
print("Rendered 20 layer-data previews and 2 overviews:", out)
