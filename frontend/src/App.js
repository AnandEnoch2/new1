import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './context/AuthContext';
import { ToastProvider } from './context/ToastContext';

// Components
import Navbar from './components/Layout/Navbar';
import Login from './components/Auth/Login';
import AdminDashboard from './components/Admin/Dashboard';
import UserDashboard from './components/User/Dashboard';
import PatientManagement from './components/Admin/PatientManagement';
import UserReports from './components/User/Reports';
import AdminReports from './components/Admin/Reports';
import Prediction from './components/Prediction/Prediction';
import Prevention from './components/Prevention/Prevention';
import UserLogin from './components/Auth/UserLogin';
import ProtectedRoute from './components/Auth/ProtectedRoute';
import Toast from './components/UI/Toast';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <ToastProvider>
          <Router>
            <div className="App">
              <Navbar />
              <main className="main-content">
                <Routes>
                  {/* Public Routes */}
                  <Route path="/login" element={<Login />} />
                  <Route path="/user_login" element={<UserLogin />} />
                  
                  {/* Admin Protected Routes */}
                  <Route 
                    path="/dashboard" 
                    element={
                      <ProtectedRoute requiredRole="admin">
                        <AdminDashboard />
                      </ProtectedRoute>
                    } 
                  />
                  <Route 
                    path="/patients" 
                    element={
                      <ProtectedRoute requiredRole="admin">
                        <PatientManagement />
                      </ProtectedRoute>
                    } 
                  />
                  <Route 
                    path="/admin_reports" 
                    element={
                      <ProtectedRoute requiredRole="admin">
                        <AdminReports />
                      </ProtectedRoute>
                    } 
                  />
                  <Route 
                    path="/prediction" 
                    element={
                      <ProtectedRoute requiredRole="admin">
                        <Prediction />
                      </ProtectedRoute>
                    } 
                  />
                  <Route 
                    path="/prevention" 
                    element={
                      <ProtectedRoute requiredRole="admin">
                        <Prevention />
                      </ProtectedRoute>
                    } 
                  />

                  {/* User Protected Routes */}
                  <Route 
                    path="/user_dashboard" 
                    element={
                      <ProtectedRoute requiredRole="user">
                        <UserDashboard />
                      </ProtectedRoute>
                    } 
                  />
                  <Route 
                    path="/user_predict" 
                    element={
                      <ProtectedRoute requiredRole="user">
                        <Prediction isUserMode={true} />
                      </ProtectedRoute>
                    } 
                  />
                  <Route 
                    path="/user_reports" 
                    element={
                      <ProtectedRoute requiredRole="user">
                        <UserReports />
                      </ProtectedRoute>
                    } 
                  />

                  {/* Default Route */}
                  <Route path="/" element={<Navigate to="/login" replace />} />
                </Routes>
              </main>
              <Toast />
            </div>
          </Router>
        </ToastProvider>
      </AuthProvider>
    </QueryClientProvider>
  );
}

export default App;