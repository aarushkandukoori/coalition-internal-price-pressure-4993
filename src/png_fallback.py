"""Pure standard-library PNG chart writer, used only if matplotlib is missing.

Helper for a toy illustration on synthetic data. It draws a two-panel black
and white line chart with a tiny built-in 5x7 bitmap font and writes an
8-bit grayscale PNG using zlib and struct. No third-party packages.
"""
import struct
import zlib

# 5x7 glyphs. Each glyph is 7 rows, each row two hex digits, bit 4 = left pixel.
FONT = {
    "A": "0E11111F111111", "B": "1E11111E11111E", "C": "0E11101010110E",
    "D": "1E11111111111E", "E": "1F10101E10101F", "F": "1F10101E101010",
    "G": "0E11101711110F", "H": "1111111F111111", "I": "0E04040404040E",
    "J": "0702020202120C", "K": "11121418141211", "L": "1010101010101F",
    "M": "111B1515111111", "N": "11111915131111", "O": "0E11111111110E",
    "P": "1E11111E101010", "Q": "0E11111115120D", "R": "1E11111E141211",
    "S": "0F10100E01011E", "T": "1F040404040404", "U": "1111111111110E",
    "V": "11111111110A04", "W": "1111111515150A", "X": "11110A040A1111",
    "Y": "11110A04040404", "Z": "1F01020408101F",
    "0": "0E11131519110E", "1": "040C040404040E", "2": "0E11010204081F",
    "3": "1F02040201110E", "4": "02060A121F0202", "5": "1F101E0101110E",
    "6": "0608101E11110E", "7": "1F010204080808", "8": "0E11110E11110E",
    "9": "0E11110F01020C", " ": "00000000000000", ".": "00000000000C0C",
    ",": "000000000C0408", "(": "02040808080402", ")": "08040202020408",
    "-": "0000001F000000", "=": "00001F001F0000", "/": "01010204081010",
}


class Canvas:
    """A white grayscale pixel canvas with lines, boxes and bitmap text."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray([255]) * (w * h)

    def dot(self, x, y, c=0):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = c

    def box(self, x0, y0, x1, y1, c=0):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, c)

    def line(self, x0, y0, x1, y1, width=2, dash=0):
        """Straight line. dash > 0 draws dash pixels on, dash pixels off."""
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        lo = width // 2
        for s in range(steps + 1):
            if dash and (s // dash) % 2 == 1:
                continue
            x = int(round(x0 + (x1 - x0) * s / steps))
            y = int(round(y0 + (y1 - y0) * s / steps))
            self.box(x - lo, y - lo, x - lo + width - 1, y - lo + width - 1)

    @staticmethod
    def text_width(s, scale):
        return max(len(s) * 6 * scale - scale, 0)

    def text(self, x, y, s, scale=2):
        """Draw upper-cased text with its top-left corner at (x, y)."""
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = int(glyph[2 * row:2 * row + 2], 16)
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        gx = x + col * scale
                        gy = y + row * scale
                        self.box(gx, gy, gx + scale - 1, gy + scale - 1)
            x += 6 * scale

    def text_center(self, cx, y, s, scale=2):
        self.text(cx - self.text_width(s, scale) // 2, y, s, scale)

    def save(self, path):
        """Write the canvas as an 8-bit grayscale PNG."""
        raw = b"".join(
            b"\x00" + bytes(self.px[y * self.w:(y + 1) * self.w]) for y in range(self.h)
        )

        def chunk(tag, data):
            crc = zlib.crc32(tag + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 0, 0, 0, 0)
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n")
            f.write(chunk(b"IHDR", ihdr))
            f.write(chunk(b"IDAT", zlib.compress(raw, 9)))
            f.write(chunk(b"IEND", b""))


def _marker(cv, x, y, style):
    """Style 0 is a filled square, style 1 is a hollow square."""
    cv.box(x - 4, y - 4, x + 4, y + 4, 0)
    if style:
        cv.box(x - 2, y - 2, x + 2, y + 2, 255)


def _panel(cv, box, xs, ylabel, series, ymax, xlabel):
    """Draw one panel. series is a list of (ys, style) pairs."""
    x0, y0, x1, y1 = box
    cv.line(x0, y1, x1, y1, width=1)
    cv.line(x0, y0, x0, y1, width=1)
    xmin, xmax = min(xs), max(xs)

    def px(x):
        return int(round(x0 + 12 + (x - xmin) / (xmax - xmin) * (x1 - x0 - 24)))

    def py(y):
        return int(round(y1 - min(max(y, 0.0), ymax) / ymax * (y1 - y0)))

    for x in xs:
        cx = px(x)
        cv.line(cx, y1, cx, y1 + 5, width=1)
        cv.text_center(cx, y1 + 9, str(x), 2)
    for i in range(5):
        yv = ymax * i / 4
        cy = py(yv)
        cv.line(x0 - 5, cy, x0, cy, width=1)
        lab = "%.2f" % yv
        cv.text(x0 - 8 - cv.text_width(lab, 2), cy - 7, lab, 2)
    cv.text(max(x0 - 60, 4), y0 - 26, ylabel, 2)
    cv.text_center((x0 + x1) // 2, y1 + 34, xlabel, 2)
    for ys, style in series:
        pts = [(px(x), py(y)) for x, y in zip(xs, ys)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], width=2, dash=6 if style else 0)
        for cx, cy in pts:
            _marker(cv, cx, cy, style)


def two_panel_chart(path, xs, panels, legend, title, subtitle, xlabel):
    """Write a 900x600 two-panel chart.

    panels is a list of two (ylabel, series, ymax) tuples.
    legend is a list of (label, style) pairs shared by both panels.
    """
    cv = Canvas(900, 600)
    cv.text_center(450, 8, title, 2)
    cv.text_center(450, 32, subtitle, 1)
    lx = 110
    for label, style in legend:
        cv.line(lx, 60, lx + 40, 60, width=2, dash=6 if style else 0)
        _marker(cv, lx + 20, 60, style)
        cv.text(lx + 50, 53, label, 2)
        lx += 50 + cv.text_width(label, 2) + 50
    boxes = [(70, 110, 420, 520), (530, 110, 880, 520)]
    for box, (ylabel, series, ymax) in zip(boxes, panels):
        _panel(cv, box, xs, ylabel, series, ymax, xlabel)
    cv.save(path)
