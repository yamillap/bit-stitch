import "@fontsource/inconsolata/700.css";
import "@fontsource/redaction-35/400.css";
import { useState } from "react";
import { Link } from "react-router-dom";
import "../App.css";

const MIN_WIDTH = 10;
const MAX_WIDTH = 150;

function Create() {
  const [previewUrl, setPreviewUrl] = useState(null);
  const [imageSize, setImageSize] = useState(null);
  const [width, setWidth] = useState(40);

  function handleFileChange(event) {
    const chosen = event.target.files[0];
    if (!chosen) return;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(URL.createObjectURL(chosen));
    setImageSize(null);
  }

  function handleImageLoad(event) {
    setImageSize({
      w: event.target.naturalWidth,
      h: event.target.naturalHeight,
    });
  }

  const rows = imageSize
    ? Math.max(1, Math.round((imageSize.h * width) / imageSize.w))
    : null;

  return (
          <main className="app">
      <div className="card" >
        <Link to="/" className="back-link">← Back</Link>
        
      <h1>bitStitch!</h1>
      <p className="subtitle">Turn any image into a row-by-row crochet pixel art pattern!</p>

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
        </>
      )}
      </div>
    </main>
    
  );
}

export default Create;