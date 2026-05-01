import { useEffect, useMemo, useState } from "react";

import { apiGet, apiPatch, apiPost } from "../api/client";
import Navbar from "../components/Navbar";
import useCurrentUser from "../hooks/useCurrentUser";
import { formatPrice } from "../utils/format";

function ProductsPage() {
  const { authLoading, authError } = useCurrentUser();

  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState("ALL");
  const [addQuantities, setAddQuantities] = useState({});
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadData() {
    try {
      const [productsData, cartData] = await Promise.all([
        apiGet("/products"),
        apiGet("/cart"),
      ]);

      setProducts(productsData);
      setCart(cartData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!authLoading && !authError) {
      loadData();
    }
  }, [authLoading, authError]);

  const cartByProductId = useMemo(() => {
    if (!cart) {
      return {};
    }

    return Object.fromEntries(
      cart.items.map((item) => [
        item.product.product_id,
        { itemId: item.id, quantity: item.quantity },
      ])
    );
  }, [cart]);

  const categories = useMemo(() => {
    return [
      ...new Set(products.map((product) => product.category.name)),
    ].sort();
  }, [products]);

  const filteredProducts = useMemo(() => {
    return products.filter((product) => {
      return (
        selectedCategory === "ALL" ||
        product.category.name === selectedCategory
      );
    });
  }, [products, selectedCategory]);

  function getAddQuantity(productId) {
    const value = addQuantities[productId];
    return value === undefined || value === "" ? 1 : Number(value);
  }

  function handleQuantityInputChange(productId, value) {
    setAddQuantities((current) => ({
      ...current,
      [productId]: value,
    }));
  }

  async function handleAddToCart(product) {
    setError("");
    setMessage("");

    const addQty = getAddQuantity(product.product_id);
    if (!Number.isInteger(addQty) || addQty <= 0) {
      setError("Podaj poprawną liczbę sztuk (większą od zera).");
      return;
    }

    const cartEntry = cartByProductId[product.product_id];
    const currentInCart = cartEntry?.quantity ?? 0;
    const newTotal = currentInCart + addQty;

    if (newTotal > product.quantity) {
      setError(
        `Nie można dodać ${addQty} szt. — w koszyku jest ${currentInCart}, dostępnych jest ${product.quantity} szt.`
      );
      return;
    }

    try {
      if (cartEntry) {
        await apiPatch(`/cart/items/${cartEntry.itemId}`, {
          quantity: newTotal,
        });
      } else {
        await apiPost("/cart/items", {
          product_id: product.product_id,
          quantity: addQty,
        });
      }

      setMessage(`Dodano „${product.product_name}” do koszyka.`);
      await loadData();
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

      <main className="catalog-layout">
        <aside className="filters-panel">
          <h2>Filtry</h2>

          <label>
            Kategoria
            <select
              value={selectedCategory}
              onChange={(event) => setSelectedCategory(event.target.value)}
            >
              <option value="ALL">Wszystkie</option>
              {categories.map((category) => (
                <option key={category} value={category}>
                  {category}
                </option>
              ))}
            </select>
          </label>

          {cart && (
            <p className="cart-summary">
              W koszyku: <strong>{cart.items_count}</strong> pozycji (
              {formatPrice(cart.total_price)})
            </p>
          )}
        </aside>

        <section className="catalog-content">
          <h1>Produkty</h1>

          {loading && <p>Ładowanie produktów...</p>}
          {error && <p className="error">{error}</p>}
          {message && <p className="success">{message}</p>}

          {!loading && (
            <>
              <p>
                Wyświetlono: {filteredProducts.length} z {products.length}
              </p>

              <div className="product-list">
                {filteredProducts.map((product) => {
                  const inCart = cartByProductId[product.product_id];
                  const stock = product.quantity;

                  return (
                    <article key={product.product_id} className="product-item">
                      <div>
                        <strong>{product.product_name}</strong>
                        <p>Kategoria: {product.category.name}</p>
                        <p>Cena: {formatPrice(product.price)}</p>
                        <p>Stan magazynowy: {stock} szt.</p>
                        {inCart && (
                          <p className="in-cart">
                            W koszyku: {inCart.quantity} szt.
                          </p>
                        )}
                      </div>

                      <div className="product-actions">
                        <label>
                          Sztuk
                          <input
                            type="number"
                            min="1"
                            max={stock}
                            value={addQuantities[product.product_id] ?? 1}
                            onChange={(event) =>
                              handleQuantityInputChange(
                                product.product_id,
                                event.target.value
                              )
                            }
                          />
                        </label>

                        <button
                          type="button"
                          disabled={stock === 0}
                          onClick={() => handleAddToCart(product)}
                        >
                          {inCart ? "Dodaj kolejne" : "Dodaj do koszyka"}
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
            </>
          )}
        </section>
      </main>
    </>
  );
}

export default ProductsPage;
