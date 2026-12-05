"""Downloadable PDF from a generated pattern"""

import io
import math
from xml.sax.saxutils import escape

from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Flowable, Paragraph, SimpleDocTemplate, Spacer

LABEL_GAP = 26  # room on the left of the grid for row numbers
MAX_CELL = 14  # biggest square size, in points
MAX_GRID_HEIGHT = 500  # keeps tall patterns from running off the page
TEXT_COLOR = HexColor("#3b3a37")
SOFT_COLOR = HexColor("#5f5c56")

TITLE = ParagraphStyle(
    "Title", fontName="Helvetica-Bold", fontSize=22, leading=26,
    textColor=TEXT_COLOR, spaceAfter=6,
)
BODY = ParagraphStyle(
    "Body", fontName="Helvetica", fontSize=10.5, leading=14,
    textColor=TEXT_COLOR, spaceAfter=3,
)
NOTE = ParagraphStyle(
    "Note", parent=BODY, fontName="Helvetica-Oblique", textColor=SOFT_COLOR,
    spaceBefore=6, spaceAfter=10,
)
HEADING = ParagraphStyle(
    "Heading", fontName="Helvetica-Bold", fontSize=14, leading=18,
    textColor=TEXT_COLOR, spaceBefore=14, spaceAfter=8,
)
ROW = ParagraphStyle(
    "Row", fontName="Helvetica", fontSize=10, leading=13,
    textColor=TEXT_COLOR, spaceAfter=4,
)


class GridFlowable(Flowable):
    """The pattern drawn as colored squares, with row numbers on the left."""

    def __init__(self, grid, hexes, avail_width):
        super().__init__()
        self.grid = grid
        self.hexes = hexes
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.cell = min(
            MAX_CELL,
            (avail_width - LABEL_GAP) / self.cols,
            MAX_GRID_HEIGHT / self.rows,
        )
        self.width = LABEL_GAP + self.cols * self.cell
        self.height = self.rows * self.cell
        self.hAlign = "CENTER"

    def wrap(self, avail_width, avail_height):
        return self.width, self.height

    def draw(self):
        c = self.canv
        cell, rows, cols = self.cell, self.rows, self.cols

        # Colored squares (grid row 0 is the top row)
        for y in range(rows):
            for x in range(cols):
                c.setFillColor(HexColor(self.hexes[self.grid[y][x]]))
                c.rect(LABEL_GAP + x * cell, (rows - 1 - y) * cell, cell, cell,
                       stroke=0, fill=1)

        # Grid lines: light between squares, darker every 5th stitch and row
        for x in range(cols + 1):
            heavy = x % 5 == 0
            c.setStrokeColor(Color(0, 0, 0, alpha=0.4 if heavy else 0.15))
            c.setLineWidth(0.6 if heavy else 0.25)
            c.line(LABEL_GAP + x * cell, 0, LABEL_GAP + x * cell, rows * cell)
        for y in range(rows + 1):
            heavy = y % 5 == 0  # y counts up from the bottom here
            c.setStrokeColor(Color(0, 0, 0, alpha=0.4 if heavy else 0.15))
            c.setLineWidth(0.6 if heavy else 0.25)
            c.line(LABEL_GAP, y * cell, LABEL_GAP + cols * cell, y * cell)

        # Row numbers: row 1 is the bottom row, then every 5th row
        c.setFillColor(SOFT_COLOR)
        c.setFont("Helvetica", 7)
        for r in range(1, rows + 1):
            if r == 1 or r % 5 == 0:
                c.drawRightString(LABEL_GAP - 4, (r - 1) * cell + cell / 2 - 2.5, str(r))


class LegendFlowable(Flowable):
    """Color swatches with their names, three per line."""

    PER_ROW = 3
    ROW_HEIGHT = 18

    def __init__(self, color_list, avail_width):
        super().__init__()
        self.color_list = color_list
        self.col_width = avail_width / self.PER_ROW
        n_rows = math.ceil(len(color_list) / self.PER_ROW)
        self.width = avail_width
        self.height = n_rows * self.ROW_HEIGHT

    def wrap(self, avail_width, avail_height):
        return self.width, self.height

    def draw(self):
        c = self.canv
        for i, color in enumerate(self.color_list):
            col, row = i % self.PER_ROW, i // self.PER_ROW
            x = col * self.col_width
            y = self.height - (row + 1) * self.ROW_HEIGHT + 3
            c.setFillColor(HexColor(color["hex"]))
            c.setStrokeColor(HexColor("#777777"))
            c.setLineWidth(0.5)
            c.rect(x, y, 11, 11, stroke=1, fill=1)
            c.setFillColor(TEXT_COLOR)
            c.setFont("Helvetica", 10)
            c.drawString(x + 17, y + 2.5, color["name"])


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SOFT_COLOR)
    canvas.drawString(doc.leftMargin, 0.45 * inch, "bitStitch")
    canvas.drawRightString(letter[0] - doc.rightMargin, 0.45 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(result):
    """Turn the dictionary from generate_pattern into PDF bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.8 * inch,
        title="bitStitch crochet pattern",
        author="bitStitch",
    )
    avail_width = letter[0] - doc.leftMargin - doc.rightMargin

    # The written pattern is plain text. Row lines start with "Row ".
    lines = [line for line in result["pattern"].splitlines() if line.strip()]
    row_lines = [line for line in lines if line.startswith("Row ")]
    stitch_line = next((line for line in lines if line.startswith("Stitch")), "")
    note_line = next((line for line in lines if line.startswith("Work back")), "")

    story = [
        Paragraph("bitStitch pattern", TITLE),
        Paragraph(f"Size: {result['width']} stitches wide by {result['rows']} rows", BODY),
        Paragraph(escape(stitch_line), BODY),
        Spacer(1, 10),
        GridFlowable(result["grid"], [c["hex"] for c in result["colors"]], avail_width),
        Spacer(1, 12),
        LegendFlowable(result["colors"], avail_width),
        Paragraph(escape(note_line), NOTE),
        Paragraph("Row-by-row instructions", HEADING),
    ]
    for line in row_lines:
        story.append(Paragraph(escape(line), ROW))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()