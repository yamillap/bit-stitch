import "@fontsource/inconsolata/700.css";
import "@fontsource/redaction-35/400.css";
import { useState } from "react";
import "../App.css";
import PatternGrid from "../components/PatternGrid";

const MIN_WIDTH = 10;
const MAX_WIDTH = 150;

function Create() {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [imageSize, setImageSize] = useState(null);
  const [width, setWidth] = useState(40);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  function handleFileChange(event) {
    const chosen = event.target.files[0];
    if (!chosen) return;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setFile(chosen);
    setPreviewUrl(URL.createObjectURL(chosen));
    setImageSize(null);
    setResult(null);
    setError("");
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

    const formData = new FormData();
    formData.append("image", file);
    formData.append("width", String(width));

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
        setResult(data);
      }
    } catch {
      setError("Couldn't reach the server. Is the backend running?");
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  const rows = imageSize
    ? Math.max(1, Math.round((imageSize.h * width) / imageSize.w))
    : null;

  return (
    <main className="app">
      <div className="card">
        <h2 className="page-title">Create your pattern</h2>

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

        {result && (
          <>
            <h3 className="section-title">Your pattern</h3>
            <PatternGrid grid={result.grid} colors={result.colors} />
            <pre className="pattern-text">{result.pattern}</pre>
          </>
        )}
      </div>
    </main>
  );
}

export default Create;