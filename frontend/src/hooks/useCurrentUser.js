import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { apiGet } from "../api/client";

function useCurrentUser() {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [authError, setAuthError] = useState("");

  useEffect(() => {
    async function loadCurrentUser() {
      try {
        const data = await apiGet("/auth/me");
        setUser(data);
      } catch (err) {
        setAuthError(err.message);
        navigate("/login");
      } finally {
        setAuthLoading(false);
      }
    }

    loadCurrentUser();
  }, [navigate]);

  return {
    user,
    authLoading,
    authError,
  };
}

export default useCurrentUser;
