import "@fontsource/inconsolata/700.css";
import "@fontsource/redaction-10/400.css";
import "@fontsource/redaction-35/400.css";

import { useState } from "react";
import "../App.css";
import PatternGrid from "../components/PatternGrid";

const MIN_WIDTH = 10;
const MAX_WIDTH = 150;
const MIN_COLORS = 3;
const MAX_COLORS = 16;


function Create() {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [imageSize, setImageSize] = useState(null);
  const [width, setWidth] = useState(40);
  const [numColors, setNumColors] = useState(10);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [pdfLoading, setPdfLoading] = useState(false);
  const [pdfError, setPdfError] = useState("");

  function handleFileChange(event) {
    const chosen = event.target.files[0];
    if (!chosen) return;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setFile(chosen);
    setPreviewUrl(URL.createObjectURL(chosen));
    setImageSize(null);
    setResult(null);
    setError("");
    setPdfError("");
  }

  function handleImageLoad(event) {
    setImageSize({
      w: event.target.naturalWidth,
      h: event.target.naturalHeight,
    });
  }

  async function handleGenerate() {
    if (!file) return;
    setLoading(true);
    setError("");
    setPdfError("");

    const formData = new FormData();
    formData.append("image", file);
    formData.append("width", String(width));
    formData.append("colors", String(numColors));

    try {
      const response = await fetch("/api/pattern", {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) {
        setError(data.error || "Something went wrong.");
        setResult(null);
      } else {
        setResult({ ...data, requestedColors: numColors });
      }
    } catch {
      setError("Couldn't reach the server. Is the backend running?");
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

    async function handleDownloadPdf() {
    if (!file || !result) return;
    setPdfLoading(true);
    setPdfError("");

    // Use the settings the pattern on screen was made with, not the current sliders
    const formData = new FormData();
    formData.append("image", file);
    formData.append("width", String(result.width));
    formData.append("colors", String(result.requestedColors));

    try {
      const response = await fetch("/api/pdf", {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        setPdfError(data.error || "Couldn't create the PDF.");
        return;
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "bitstitch pattern.pdf";
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch {
      setPdfError("Couldn't reach the server. Is the backend running?");
    } finally {
      setPdfLoading(false);
    }
  }

  const rows = imageSize
    ? Math.max(1, Math.round((imageSize.h * width) / imageSize.w))
    : null;
    const outOfDate =
    result && (result.width !== width || result.requestedColors !== numColors);

  return (
    <main className="app">
      <h1 className="page-title">Create your pattern</h1>

      <div className="create-layout">
        <section className="card" aria-labelledby="image-heading">
          <h2 id="image-heading">Your image</h2>

          <div className="field">
            <label htmlFor="image">Choose an image</label>
            <input
              id="image"
              type="file"
              accept="image/*"
              onChange={handleFileChange}
            />
          </div>

          {previewUrl && (
            <>
              <img
                className="preview"
                src={previewUrl}
                alt="Your chosen image"
                onLoad={handleImageLoad}
              />

              <div className="field">
                <label htmlFor="width">Pattern width: {width} stitches</label>
                <input
                  id="width"
                  type="range"
                  min={MIN_WIDTH}
                  max={MAX_WIDTH}
                  value={width}
                  onChange={(e) => setWidth(Number(e.target.value))}
                />
                {rows && (
                  <p>
                    About {width} stitches wide by {rows} rows
                  </p>
                )}
              </div>
                            <div className="field">
                <label htmlFor="colors">Number of colors: {numColors}</label>
                <input
                  id="colors"
                  type="range"
                  min={MIN_COLORS}
                  max={MAX_COLORS}
                  value={numColors}
                  onChange={(e) => setNumColors(Number(e.target.value))}
                />
                <p className="hint">
                  More colors keeps small details like eyes and outlines. Fewer
                  colors is easier to crochet.
                </p>
              </div>

              <button
                type="button"
                className="button"
                onClick={handleGenerate}
                disabled={loading}
              >
                {loading ? "Generating..." : "Generate pattern"}
              </button>
            </>
          )}

          <div aria-live="polite">
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
          </div>
        </section>

        <section className="card" aria-labelledby="pattern-heading">
          <h2 id="pattern-heading">Your pattern</h2>

          {result ? (
            <>
              <p>
                {result.width} stitches wide by {result.rows} rows
              </p>
              {outOfDate && (
                <p className="hint">
                  The slider has changed. Click Generate pattern to update.
                </p>
              )}
              <PatternGrid grid={result.grid} colors={result.colors} />
                                    <button
                type="button"
                className="button pdf-button"
                onClick={handleDownloadPdf}
                disabled={pdfLoading}
              >
                {pdfLoading ? "Preparing PDF..." : "Pattern PDF"}
              </button>
              <div aria-live="polite">
                {pdfError && (
                  <p className="error" role="alert">
                    {pdfError}
                  </p>
                )}
              </div>
            </>
          ) : (
            <p className="placeholder">
              {loading
                ? "Generating your pattern..."
                : "Your pattern will appear here after you click Generate."}
            </p>
          )}
        </section>
      </div>
    </main>
  );
}

export default Create;