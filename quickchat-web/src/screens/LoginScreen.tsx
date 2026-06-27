import { useEffect, useState } from "react";
import { useAuth } from "../components/AuthContext";
import { useNavigate } from "react-router-dom";


function LoginScreen() {
  let { authManager } = useAuth();
  const navigate = useNavigate();

  let [email, setEmail] = useState("");
  let [password, setPassword] = useState("");
  let [login, setLogin] = useState(false);

  useEffect(() => {
    async function loginFn() {
      if (!login) {
      }
      try {
        if (await authManager.login(email, password)) {
          navigate('/home');
        }
      } finally {
        login = false;
      }
    }
    loginFn()
  }, [login]);



  return (
    <div>
      <form onSubmit={(e) => { e.preventDefault(); setLogin(true) }}>
        <h2>Login</h2>

        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <button type="submit">Login</button>
      </form>
    </div >
  );
}

export default LoginScreen;