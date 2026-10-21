import { Routes, Route, Navigate } from 'react-router-dom';

import Login from './pages/Login';

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/dashboard" element={<h1>Dashboard (coming next)</h1>} />
      <Route path="*" element={<Navigate to="/login" />} />
    </Routes>
  );
}

export default App;