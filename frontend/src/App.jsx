import { Routes, Route, Navigate } from 'react-router-dom';

import ProtectedRoute from './components/ProtectedRoute';
import Dashboard from './pages/Dashboard';
import Login from './pages/Login';
import Register from './pages/Register';
import Board from './pages/Board';
import Workspace from './pages/Workspace';
import AcceptInvite from './pages/AcceptInvite';
import Members from './pages/Members';
import Billing from './pages/Billing';

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/org/:orgId"
        element={<ProtectedRoute><Workspace /></ProtectedRoute>}
      />
      <Route
        path="/org/:orgId/project/:projectId"
        element={<ProtectedRoute><Board /></ProtectedRoute>}
      />
      <Route path="/accept-invite/:token" element={<AcceptInvite />} />
      <Route
        path="/org/:orgId/members"
        element={<ProtectedRoute><Members /></ProtectedRoute>}
      />
      <Route
        path="/org/:orgId/billing"
        element={<ProtectedRoute><Billing /></ProtectedRoute>}
      />
      <Route path="*" element={<Navigate to="/login" />} />
    </Routes>
  );
}

export default App;