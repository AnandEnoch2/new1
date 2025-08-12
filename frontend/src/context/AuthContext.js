import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [role, setRole] = useState(null); // 'admin' or 'user'

  // API base URL - adjust to your Flask backend
  const API_BASE_URL = process.env.NODE_ENV === 'production' 
    ? window.location.origin 
    : 'http://localhost:5000';

  // Configure axios defaults
  axios.defaults.baseURL = API_BASE_URL;
  axios.defaults.withCredentials = true;

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      // Check if user is logged in by making a request to a protected endpoint
      const response = await axios.get('/check_auth');
      if (response.data.authenticated) {
        setUser(response.data.user);
        setRole(response.data.role);
      }
    } catch (error) {
      // User is not authenticated
      console.log('User not authenticated');
    } finally {
      setLoading(false);
    }
  };

  const login = async (username, password, userType = 'admin') => {
    try {
      const endpoint = userType === 'user' ? '/user_login' : '/login';
      const response = await axios.post(endpoint, {
        username,
        password
      });

      if (response.data.success || response.status === 200) {
        setUser({ username });
        setRole(userType);
        return { success: true };
      } else {
        return { success: false, error: response.data.error || 'Login failed' };
      }
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.error || 'Login failed' 
      };
    }
  };

  const logout = async () => {
    try {
      await axios.get('/logout');
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      setUser(null);
      setRole(null);
      window.location.href = '/login';
    }
  };

  const value = {
    user,
    role,
    loading,
    login,
    logout,
    isAuthenticated: !!user,
    isAdmin: role === 'admin',
    isUser: role === 'user'
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};