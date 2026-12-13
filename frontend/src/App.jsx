import { Navigate, Route, Routes } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute.jsx';
import { useAuth } from './context/AuthContext.jsx';
import AdminDashboardPage from './pages/AdminDashboardPage.jsx';
import AdminEventsPage from './pages/AdminEventsPage.jsx';
import BookingsPage from './pages/BookingsPage.jsx';
import DashboardPage from './pages/DashboardPage.jsx';
import LoginPage from './pages/LoginPage.jsx';
import NotFoundPage from './pages/NotFoundPage.jsx';
import RegisterPage from './pages/RegisterPage.jsx';

function HomeRedirect() {
  const { user } = useAuth();
  return <Navigate to={user ? (user.role === 'ADMIN' ? '/admin' : '/dashboard') : '/login'} replace />;
}

export default function App() {
  return <Routes>
    <Route path="/" element={<HomeRedirect />} />
    <Route path="/login" element={<LoginPage />} />
    <Route path="/register" element={<RegisterPage />} />
    <Route element={<ProtectedRoute />}>
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/my-bookings" element={<BookingsPage />} />
    </Route>
    <Route element={<ProtectedRoute adminOnly />}>
      <Route path="/admin" element={<AdminDashboardPage />} />
      <Route path="/admin/events" element={<AdminEventsPage />} />
    </Route>
    <Route path="*" element={<NotFoundPage />} />
  </Routes>;
}
