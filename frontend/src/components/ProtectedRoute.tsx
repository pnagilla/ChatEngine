import { Navigate, useLocation } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

interface ProtectedRouteProps {
  children: React.ReactNode;
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children }) => {
  const { isAuthenticated, isGuest } = useAuthStore();
  const location = useLocation();

  // Allow access for authenticated users or guests
  if (isAuthenticated || isGuest) {
    return <>{children}</>;
  }

  // Redirect to login and save the attempted URL
  return <Navigate to="/login" state={{ from: location.pathname }} replace />;
};
