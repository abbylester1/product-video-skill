# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["fonttools[woff]", "skia-python"]
# ///
"""Make the brand files from the website folder: static Manrope fonts and the logo.

    uv run brand.py "/path/to/website"
"""
import pathlib
import re
import sys

import skia
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

site, here = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parent
for role, weight in (("cond", 600), ("label", 700), ("labelm", 500)):
    font = instantiateVariableFont(TTFont(site / "local-build/assets/fonts/manrope-latin-wght.woff2"), {"wght": weight})
    font.flavor = None
    font.save(here / "fonts" / f"{role}.ttf")

svg = (site / "video/avinya-logo.svg").read_text()   # the brand's own colours
(here / "brand/logo.svg").write_text(svg)
dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(svg.encode()))
surface = skia.Surface(2540, 532)
dom.setContainerSize(skia.Size(2540, 532))
with surface as canvas:
    dom.render(canvas)
surface.makeImageSnapshot().save(str(here / "brand/logo.png"), skia.kPNG)
