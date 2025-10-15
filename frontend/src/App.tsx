import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { authService } from './services/auth.service';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import PollGenerationPage from './pages/PollGenerationPage';
import Layout from './components/layout/Layout';

function PrivateRoute({ children }: { children: React.ReactNode }) {
  return authService.isAuthenticated() ? <>{children}</> : <Navigate to="/login" />;
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route
          path="/"
          element={
            <PrivateRoute>
              <Layout />
            </PrivateRoute>
          }
        >
          <Route index element={<Navigate to="/poll" />} />
          <Route path="poll" element={<PollGenerationPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
