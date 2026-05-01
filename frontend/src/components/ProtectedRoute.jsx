import useCurrentUser from "../hooks/useCurrentUser";

function ProtectedRoute({ children }) {
  const { authLoading, authError } = useCurrentUser();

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

  return children;
}

export default ProtectedRoute;
