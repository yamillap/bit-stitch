import { Link } from "react-router-dom";
import "../App.css";
import heroArt from "../assets/hero-art.png";
import logo from "../assets/logo.png";

const FEATURES = [
  {
    title: "Picture to Pattern",
    text: "Shrink any picture to a stitch grid. Drag the size to choose how big or detailed it gets.",
  },
  {
    title: "Color Management",
    text: "Reduces thousands of colors to a few yarn-friendly shades.",
  },
  {
    title: "Generates Instructions",
    text: "Get a clear written pattern with a downloadable PDF!",
  },
];

function Home() {
  return (
    <main className="app">
      <section className="hero">
        <div className="hero-text">
          <h1 className="hero-title">
            <img src={logo} alt="" className="hero-logo" />
            bitStitch!
          </h1>
          <p className="tagline">Turn any picture into a crochet pattern</p>
          <Link to="/create" className="button">
            Get Started
          </Link>
        </div>
                <div className="hero-art">
          <img
            src={heroArt}
            alt="Pixelated preview of an example crochet pattern"
          />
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

      
    </main>
  );
}

export default Home;