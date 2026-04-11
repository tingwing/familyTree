import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ConfigProvider } from "./contexts/ConfigContext";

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

const queryClient = new QueryClient();

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem("access_token");
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ConfigProvider>
        <BrowserRouter>
        <Routes>
          <Route path="/" element={<Navigate to="/login" replace />} />

          {/* Auth routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/family-trees" element={<ProtectedRoute><FamilyTreeList /></ProtectedRoute>} />
          <Route path="/family-trees/create" element={<ProtectedRoute><CreateFamilyTree /></ProtectedRoute>} />
          <Route path="/family-trees/search" element={<ProtectedRoute><FamilyTreeSearch /></ProtectedRoute>} />
          <Route path="/family-trees/:id" element={<ProtectedRoute><FamilyTreeDetail /></ProtectedRoute>} />
          <Route path="/family-trees/:id/settings" element={<ProtectedRoute><FamilyTreeSettings /></ProtectedRoute>} />
          <Route path="/family-trees/:id/join" element={<ProtectedRoute><JoinFamilyTree /></ProtectedRoute>} />

          {/* Join requests */}
          <Route path="/join-requests" element={<ProtectedRoute><JoinRequestsPage /></ProtectedRoute>} />

          {/* My family trees */}
          <Route path="/my-family-trees" element={<ProtectedRoute><MyFamilyTrees /></ProtectedRoute>} />

          {/* Settings */}
          <Route path="/settings" element={<ProtectedRoute><UserSettings /></ProtectedRoute>} />

          {/* Help */}
          <Route path="/help" element={<ProtectedRoute><HelpCenter /></ProtectedRoute>} />

          {/* Terms & Privacy */}
          <Route path="/terms" element={<TermsOfService />} />
          <Route path="/privacy" element={<PrivacyPolicy />} />

          {/* Catch all */}
          <Route path="*" element={<div>404 Not Found</div>} />
        </Routes>
        </BrowserRouter>
      </ConfigProvider>
    </QueryClientProvider>
  );
}

export default App;
