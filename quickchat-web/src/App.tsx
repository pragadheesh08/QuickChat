import "./App.css"
import { AuthProvider } from "./components/AuthContext";
import Dashboard from "./screens/Dashboard";
import LoginScreen from "./screens/LoginScreen";
import { Route, Routes } from "react-router-dom";


function App() {
  return (
    <>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<LoginScreen />} />
          <Route path="/home" element={<Dashboard />} />
        </Routes>
      </AuthProvider >
    </>
  );
}

export default App;