import { Link, NavLink } from "react-router-dom";

function Navbar() {
  return (
    <header className="navbar">
      <nav className="navbar-inner" aria-label="Main">
        <Link to="/" className="brand">
          bitStitch!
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