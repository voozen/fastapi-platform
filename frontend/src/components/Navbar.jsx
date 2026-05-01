import { Link, useNavigate } from "react-router-dom";

import { apiPost } from "../api/client";

function Navbar() {
  const navigate = useNavigate();

  async function handleLogout() {
    try {
      await apiPost("/auth/logout", {});
    } catch (err) {
      console.error(err);
    } finally {
      navigate("/login");
    }
  }

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <Link to="/dashboard">ZTP Sklep</Link>
      </div>

      <div className="navbar-links">
        <Link to="/dashboard">Panel</Link>
        <Link to="/products">Produkty</Link>
        <Link to="/cart">Koszyk</Link>
      </div>

      <button type="button" onClick={handleLogout}>
        Wyloguj
      </button>
    </nav>
  );
}

export default Navbar;
