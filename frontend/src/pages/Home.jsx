import { Link } from "react-router-dom";
import "../App.css";

const FEATURES = [
  {
    title: "Smart Pixelation",
    text: "Shrink any picture to a stitch grid. Drag the size to choose how big or detailed it gets.",
  },
  {
    title: "Color Management",
    text: "Boil thousands of colors down to a few yarn-friendly shades with simple names.",
  },
  {
    title: "Row-by-Row Instructions",
    text: "Get a clear written pattern, with repeated rows grouped so it's quick to follow.",
  },
];

function Home() {
  return (
    <main className="app">
      <section className="hero">
        <div className="hero-text">
          <h1>bitStitch</h1>
          <p className="tagline">Turn any picture into a crochet pattern.</p>
          <Link to="/create" className="button">
            Get Started
          </Link>
        </div>
        <div className="hero-art" aria-hidden="true">
          {/* artwork goes here later */}
        </div>
      </section>

      <section className="features">
        {FEATURES.map((feature) => (
          <div className="card feature" key={feature.title}>
            <h2>{feature.title}</h2>
            <p>{feature.text}</p>
          </div>
        ))}
      </section>

      <section className="cta">
        <Link to="/create" className="button">
          Start a new pattern
        </Link>
      </section>
    </main>
  );
}

export default Home;