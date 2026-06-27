import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { authLogin } from "../services/auth";

function LoginScreen() {
  const navigate = useNavigate();

  let [email, setEmail] = useState("");
  let [password, setPassword] = useState("");
  let [login, setLogin] = useState(false);
  let [showPassword, setShowPassword] = useState(false);
  let [error, setError] = useState("")

  useEffect(() => {
    async function loginFn() {
      if (!login) {
        return;
      }
      try {
        const err = await authLogin(email, password);
        if (!err) {
          navigate('/home');
        } else {
          console.log("login failed, " + err);
          setError(err);
        }
      } finally {
        login = false;
      }
    }
    loginFn()
  }, [login]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100 px-4">
      <div className="w-full max-w-md bg-white rounded-2xl shadow-lg p-8">
        <h1 className="text-3xl font-bold text-center text-gray-800">
          Welcome Back
        </h1>
        <p className="text-center text-gray-500 mt-2">
          Sign in to your account
        </p>

        <form className="mt-8 space-y-5" onSubmit={(e) => { e.preventDefault(); setLogin(true); }}>
          {/* Email */}
          <div>
            <label className="block text-gray-700 mb-2">Email</label>
            <input
              type="email"
              placeholder="Enter your email"
              className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          {/* Password */}
          <div>
            <label className="block text-gray-700 mb-2">Password</label>

            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                placeholder="Enter your password"
                className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />

              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-4 top-3 text-sm text-blue-500"
              >
                {showPassword ? "Hide" : "Show"}
              </button>
            </div>
          </div>

          {/* Remember Me */}
          <div className={`flex justify-between items-center text-sm ${!error ? "bg-red" : ""}`}>
            {error}
          </div>

          {/* Login Button */}
          <button
            type="submit"
            className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition"
          >
            Login
          </button>
        </form>

        <p className="text-center mt-6 text-gray-600">
          Don't have an account?{" "}
          <a href="#" className="text-blue-600 font-medium hover:underline">
            Sign Up
          </a>
        </p>
      </div>
    </div>
  );
}

export default LoginScreen;