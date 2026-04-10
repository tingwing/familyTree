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
import CreateFamilyTree from "./pages/CreateFamilyTree";
import FamilyTreeSettings from "./pages/FamilyTreeSettings";
import JoinFamilyTree from "./pages/JoinFamilyTree";
import UserSettings from "./pages/UserSettings";
import HelpCenter from "./pages/HelpCenter";
import TermsOfService from "./pages/TermsOfService";
import PrivacyPolicy from "./pages/PrivacyPolicy";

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
          <Route path="/family-trees/create" element={<CreateFamilyTree />} />
          <Route path="/family-trees/:id/settings" element={<FamilyTreeSettings />} />
          <Route path="/family-trees/:id/join" element={<JoinFamilyTree />} />

          {/* Search route */}
          <Route path="/family-trees/search" element={<FamilyTreeSearch />} />

          {/* Join requests */}
          <Route path="/join-requests" element={<JoinRequestsPage />} />

          {/* My family trees */}
          <Route path="/my-family-trees" element={<MyFamilyTrees />} />

          {/* Settings */}
          <Route path="/settings" element={<UserSettings />} />

          {/* Help */}
          <Route path="/help" element={<HelpCenter />} />

          {/* Terms & Privacy */}
          <Route path="/terms" element={<TermsOfService />} />
          <Route path="/privacy" element={<PrivacyPolicy />} />

          {/* Catch all */}
          <Route path="*" element={<div>404 Not Found</div>} />
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
}

export default App;
