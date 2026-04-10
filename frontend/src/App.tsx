import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { ConfigProvider } from "./contexts/ConfigContext";

function App() {
  return (
    <ConfigProvider>
      <BrowserRouter>
        <Routes>
          {/* Public routes */}
          <Route path="/" element={<Navigate to="/login" replace />} />

          {/* Auth routes */}
          <Route path="/login" element={<div>Login Page</div>} />
          <Route path="/register" element={<div>Register Page</div>} />

          {/* Protected routes */}
          <Route path="/dashboard" element={<div>Dashboard</div>} />
          <Route path="/family-trees" element={<div>Family Trees</div>} />
          <Route path="/family-trees/:id" element={<div>Family Tree Detail</div>} />

          {/* Catch all */}
          <Route path="*" element={<div>404 Not Found</div>} />
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
}

export default App;
