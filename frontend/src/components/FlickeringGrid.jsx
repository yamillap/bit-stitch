import { useEffect, useRef } from "react";

function FlickeringGrid({
  squareSize = 4,
  gridGap = 6,
  colors = ["#e8a0b8", "#9fcba8"],
  maxOpacity = 0.4,
  flickerChance = 0.3,
}) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    const reduceMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;
    const dpr = window.devicePixelRatio || 1;
    const cell = squareSize + gridGap;

    let cols = 0;
    let rows = 0;
    let opacities = [];
    let colorIndexes = [];
    let animationId = 0;
    let lastTime = performance.now();
    let lastDraw = 0;

    function setup() {
      const { width, height } = canvas.getBoundingClientRect();
      canvas.width = width * dpr;
      canvas.height = height * dpr;
      cols = Math.ceil(width / cell);
      rows = Math.ceil(height / cell);
      opacities = Array.from({ length: cols * rows }, () => Math.random() * maxOpacity);
      colorIndexes = Array.from({ length: cols * rows }, () =>
        Math.floor(Math.random() * colors.length)
      );
    }

    function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (let i = 0; i < cols; i++) {
        for (let j = 0; j < rows; j++) {
          const k = i * rows + j;
          ctx.globalAlpha = opacities[k];
          ctx.fillStyle = colors[colorIndexes[k]];
          ctx.fillRect(i * cell * dpr, j * cell * dpr, squareSize * dpr, squareSize * dpr);
        }
      }
    }

    function animate(time) {
      animationId = requestAnimationFrame(animate);
      if (time - lastDraw < 33) return; // about 30 frames per second is plenty
      lastDraw = time;
      const delta = Math.min((time - lastTime) / 1000, 0.1);
      lastTime = time;

      for (let k = 0; k < opacities.length; k++) {
        if (Math.random() < flickerChance * delta) {
          opacities[k] = Math.random() * maxOpacity;
        }
      }
      draw();
    }

    setup();
    draw();
    if (!reduceMotion) animationId = requestAnimationFrame(animate);

    const observer = new ResizeObserver(() => {
      setup();
      draw();
    });
    observer.observe(canvas);

    return () => {
      cancelAnimationFrame(animationId);
      observer.disconnect();
    };
  }, [squareSize, gridGap, colors, maxOpacity, flickerChance]);

  return <canvas ref={canvasRef} className="flickering-grid" aria-hidden="true" />;
}

export default FlickeringGrid;