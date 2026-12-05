import { Link, NavLink } from "react-router-dom";
import logo from "../assets/logo.png";

function Navbar() {
  return (
    <header className="navbar">
      <nav className="navbar-inner" aria-label="Main">
        <Link to="/" className="brand">
          <img src={logo} alt="" className="brand-logo" />
          <span>bitStitch!</span>
        </Link>
        <div className="nav-links">
          <NavLink to="/" end className="nav-link">
            Home
          </NavLink>
          <NavLink to="/create" className="nav-link">
            Get Started
          </NavLink>
        </div>
      </nav>
    </header>
  );
}

export default Navbar;