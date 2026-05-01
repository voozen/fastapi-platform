import Navbar from "../components/Navbar";
import useCurrentUser from "../hooks/useCurrentUser";

function DashboardPage() {
  const { user, authLoading, authError } = useCurrentUser();

  if (authLoading) {
    return (
      <main className="page">
        <section className="card">
          <p>Ładowanie danych użytkownika...</p>
        </section>
      </main>
    );
  }

  if (authError) {
    return (
      <main className="page">
        <section className="card">
          <p className="error">{authError}</p>
        </section>
      </main>
    );
  }

  return (
    <>
      <Navbar />

      <main className="page content-page">
        <section className="card wide-card">
          <h1>Panel użytkownika</h1>

          <p>Witaj w sklepie ZTP.</p>

          <div className="details">
            <p>
              <strong>ID:</strong> {user.id}
            </p>
            <p>
              <strong>Email:</strong> {user.email}
            </p>
            <p>
              <strong>Imię:</strong> {user.first_name}
            </p>
            <p>
              <strong>Nazwisko:</strong> {user.last_name}
            </p>
            <p>
              <strong>Konto aktywne:</strong> {user.is_active ? "tak" : "nie"}
            </p>
          </div>
        </section>
      </main>
    </>
  );
}

export default DashboardPage;
