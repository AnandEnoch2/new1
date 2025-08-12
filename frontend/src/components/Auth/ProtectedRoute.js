import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

const ProtectedRoute = ({ children, requiredRole }) => {
  const { user, role, loading } = useAuth();

  if (loading) {
    return (
      <div className="d-flex justify-content-center align-items-center" style={{ minHeight: '400px' }}>
        <div className="spinner-custom"></div>
      </div>
    );
  }

  if (!user) {
    // Not authenticated - redirect to appropriate login
    return <Navigate to={requiredRole === 'user' ? '/user_login' : '/login'} replace />;
  }

  if (requiredRole && role !== requiredRole) {
    // Wrong role - redirect to appropriate dashboard or login
    if (role === 'admin') {
      return <Navigate to="/dashboard" replace />;
    } else if (role === 'user') {
      return <Navigate to="/user_dashboard" replace />;
    } else {
      return <Navigate to="/login" replace />;
    }
  }

  return children;
};

export default ProtectedRoute;