import os
import sys
import tempfile
import unittest
from unittest import mock

from PIL import Image

import make_digging_gif as animation


class PopIconTests(unittest.TestCase):
    def setUp(self):
        self.pops = animation.POPS[:]
        self.day = animation.DAY.copy()
        self.night = animation.NIGHT.copy()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self.restore_palettes)

    def restore_palettes(self):
        animation.POPS[:] = self.pops
        for palette, original in ((animation.DAY, self.day), (animation.NIGHT, self.night)):
            palette.clear()
            palette.update(original)

    def test_png_and_svg_icons(self):
        png = os.path.join(self.tmp.name, "icon.png")
        Image.new("RGBA", (24, 12), (0, 0, 255, 255)).save(png)
        svg = os.path.join(self.tmp.name, "icon.SVG")
        with open(svg, "w", encoding="utf-8") as file:
            file.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 12">'
                       '<rect x="3" y="3" width="6" height="6" fill="#ff0000"/></svg>')

        animation.load_pop_icons([png, svg])

        self.assertEqual(len(animation.POPS), 2)
        png_rows, png_keys = animation.POPS[0]
        self.assertEqual((len(png_rows[0]), len(png_rows)), (12, 6))
        self.assertEqual(animation.DAY[png_keys[png_rows[0][0]]], (0, 0, 255, 255))
        svg_rows, svg_keys = animation.POPS[1]
        self.assertEqual((len(svg_rows[0]), len(svg_rows)), (12, 12))
        self.assertEqual(svg_rows[0][0], ".")
        self.assertEqual(animation.NIGHT[svg_keys[svg_rows[5][5]]], (255, 0, 0, 255))

    def test_svg_without_cairosvg_reports_installation(self):
        with mock.patch.dict(sys.modules, {"cairosvg": None}):
            with self.assertRaisesRegex(SystemExit, "pip install CairoSVG"):
                animation.load_pop_icons(["icon.svg"])


if __name__ == "__main__":
    unittest.main()
