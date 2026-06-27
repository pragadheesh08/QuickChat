import "./App.css"
import Dashboard from "./screens/Dashboard";
import LoginScreen from "./screens/LoginScreen";
import { Route, Routes } from "react-router-dom";


function App() {
  return (
    <>
      <Routes>
        <Route path="/" element={<LoginScreen />} />
        <Route path="/home" element={<Dashboard />} />
      </Routes>
    </>
  );
}

export default App;