import { useEffect, useState } from "react";

import { apiDelete, apiGet, apiPatch } from "../api/client";
import Navbar from "../components/Navbar";
import useCurrentUser from "../hooks/useCurrentUser";
import { formatPrice, lineTotal } from "../utils/format";

function CartPage() {
  const { authLoading, authError } = useCurrentUser();

  const [cart, setCart] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadCart() {
    try {
      const data = await apiGet("/cart");
      setCart(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!authLoading && !authError) {
      loadCart();
    }
  }, [authLoading, authError]);

  async function handleUpdateQuantity(item, newQuantity) {
    setError("");
    setMessage("");

    if (newQuantity <= 0) {
      return;
    }

    try {
      await apiPatch(`/cart/items/${item.id}`, { quantity: newQuantity });
      setMessage("Zaktualizowano ilość w koszyku.");
      await loadCart();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleRemoveItem(itemId) {
    setError("");
    setMessage("");

    try {
      await apiDelete(`/cart/items/${itemId}`);
      setMessage("Produkt usunięty z koszyka.");
      await loadCart();
    } catch (err) {
      setError(err.message);
    }
  }

  if (authLoading) {
    return (
      <main className="page">
        <section className="card">
          <p>Sprawdzanie sesji...</p>
        </section>
      </main>
    );
  }

  if (authError) {
    return null;
  }

  return (
    <>
      <Navbar />

      <main className="page content-page">
        <section className="card wide-card">
          <h1>Koszyk</h1>

          {loading && <p>Ładowanie koszyka...</p>}
          {error && <p className="error">{error}</p>}
          {message && <p className="success">{message}</p>}

          {!loading && cart && (
            <>
              <div className="details">
                <p>
                  <strong>Liczba pozycji:</strong> {cart.items_count}
                </p>
                <p>
                  <strong>Suma koszyka:</strong> {formatPrice(cart.total_price)}
                </p>
              </div>

              {cart.items.length === 0 ? (
                <p>Koszyk jest pusty.</p>
              ) : (
                <div className="cart-list">
                  {cart.items.map((item) => {
                    const unitPrice = item.product.price;
                    const itemTotal = lineTotal(unitPrice, item.quantity);

                    return (
                      <article key={item.id} className="cart-item">
                        <div>
                          <strong>{item.product.product_name}</strong>
                          <p>Cena jednostkowa: {formatPrice(unitPrice)}</p>
                          <p>Ilość: {item.quantity} szt.</p>
                          <p>Wartość pozycji: {formatPrice(itemTotal)}</p>
                        </div>

                        <div className="cart-item-actions">
                          <button
                            type="button"
                            onClick={() =>
                              handleUpdateQuantity(item, item.quantity - 1)
                            }
                            disabled={item.quantity <= 1}
                          >
                            −
                          </button>

                          <button
                            type="button"
                            onClick={() =>
                              handleUpdateQuantity(item, item.quantity + 1)
                            }
                          >
                            +
                          </button>

                          <button
                            type="button"
                            className="danger-button"
                            onClick={() => handleRemoveItem(item.id)}
                          >
                            Usuń
                          </button>
                        </div>
                      </article>
                    );
                  })}
                </div>
              )}
            </>
          )}
        </section>
      </main>
    </>
  );
}

export default CartPage;
