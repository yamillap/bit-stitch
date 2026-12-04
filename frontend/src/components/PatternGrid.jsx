import { useEffect, useRef } from "react";

const LABEL_GAP = 32; // room on the left for row numbers

function PatternGrid({ grid, colors }) {
  const canvasRef = useRef(null);
  const rows = grid.length;
  const cols = grid[0].length;
  const cell = Math.max(4, Math.min(16, Math.floor(560 / cols)));
  const widthPx = LABEL_GAP + cols * cell;
  const heightPx = rows * cell;

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    canvas.width = widthPx * dpr;
    canvas.height = heightPx * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, widthPx, heightPx);

    // Colored squares
    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) {
        ctx.fillStyle = colors[grid[y][x]].hex;
        ctx.fillRect(LABEL_GAP + x * cell, y * cell, cell, cell);
      }
    }

    // Faint lines between squares, when the squares are big enough to need them
    if (cell >= 8) {
      ctx.strokeStyle = "rgba(0, 0, 0, 0.12)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (let x = 0; x <= cols; x++) {
        ctx.moveTo(LABEL_GAP + x * cell + 0.5, 0);
        ctx.lineTo(LABEL_GAP + x * cell + 0.5, heightPx);
      }
      for (let y = 0; y <= rows; y++) {
        ctx.moveTo(LABEL_GAP, y * cell + 0.5);
        ctx.lineTo(LABEL_GAP + cols * cell, y * cell + 0.5);
      }
      ctx.stroke();
    }

    // Outline so white squares don't disappear into the card
    ctx.strokeStyle = "rgba(0, 0, 0, 0.3)";
    ctx.lineWidth = 1;
    ctx.strokeRect(LABEL_GAP + 0.5, 0.5, cols * cell - 1, heightPx - 1);

    // Row numbers: row 1 is the bottom row, then every 5th row
    ctx.fillStyle = "#5f5c56";
    ctx.font = "700 11px Inconsolata, monospace";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let r = 1; r <= rows; r++) {
      if (r === 1 || r % 5 === 0) {
        ctx.fillText(String(r), LABEL_GAP - 6, (rows - r) * cell + cell / 2);
      }
    }
  }, [grid, colors, rows, cols, cell, widthPx, heightPx]);

  return (
    <>
      <div className="grid-scroll">
        <canvas
          ref={canvasRef}
          style={{ width: widthPx, height: heightPx }}
          role="img"
          aria-label={`Pattern grid, ${cols} stitches wide by ${rows} rows. The written pattern below describes every row.`}
        />
      </div>
      <ul className="legend">
        {colors.map((color) => (
          <li key={color.name}>
            <span
              className="swatch"
              style={{ background: color.hex }}
              aria-hidden="true"
            />
            {color.name}
          </li>
        ))}
      </ul>
    </>
  );
}

export default PatternGrid;