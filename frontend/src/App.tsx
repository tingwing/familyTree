import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { ConfigProvider } from "./contexts/ConfigContext";

// Pages
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import FamilyTreeList from "./pages/FamilyTreeList";
import FamilyTreeDetail from "./pages/FamilyTreeDetail";
import FamilyTreeSearch from "./pages/FamilyTreeSearch";
import JoinRequestsPage from "./pages/JoinRequestsPage";
import MyFamilyTrees from "./pages/MyFamilyTrees";

function App() {
  return (
    <ConfigProvider>
      <BrowserRouter>
        <Routes>
          {/* Public routes */}
          <Route path="/" element={<Navigate to="/login" replace />} />

          {/* Auth routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Protected routes */}
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/family-trees" element={<FamilyTreeList />} />
          <Route path="/family-trees/:id" element={<FamilyTreeDetail />} />
          <Route path="/family-trees/create" element={<div>Create Family Tree (TODO)</div>} />
          <Route path="/family-trees/:id/settings" element={<div>Family Tree Settings (TODO)</div>} />
          <Route path="/family-trees/:id/join" element={<div>Join Family Tree (TODO)</div>} />

          {/* Search route */}
          <Route path="/family-trees/search" element={<FamilyTreeSearch />} />

          {/* Join requests */}
          <Route path="/join-requests" element={<JoinRequestsPage />} />

          {/* My family trees */}
          <Route path="/my-family-trees" element={<MyFamilyTrees />} />

          {/* Settings */}
          <Route path="/settings" element={<div>User Settings (TODO)</div>} />

          {/* Help */}
          <Route path="/help" element={<div>Help Center (TODO)</div>} />

          {/* Terms & Privacy */}
          <Route path="/terms" element={<div>Terms of Service (TODO)</div>} />
          <Route path="/privacy" element={<div>Privacy Policy (TODO)</div>} />

          {/* Catch all */}
          <Route path="*" element={<div>404 Not Found</div>} />
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
}

export default App;
