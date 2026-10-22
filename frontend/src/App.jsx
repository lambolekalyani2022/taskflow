import { Routes, Route, Navigate } from 'react-router-dom';

import ProtectedRoute from './components/ProtectedRoute';
import Dashboard from './pages/Dashboard';
import Login from './pages/Login';
import Register from './pages/Register';
import Board from './pages/Board';
import Workspace from './pages/Workspace';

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
      <Route path="*" element={<Navigate to="/login" />} />
    </Routes>
  );
}

export default App;