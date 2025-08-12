import React, { useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { useNavigate, Link } from 'react-router-dom';

const Login = () => {
  const [formData, setFormData] = useState({
    username: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  
  const { login } = useAuth();
  const { error: showError, success: showSuccess } = useToast();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const result = await login(formData.username, formData.password, 'admin');
      
      if (result.success) {
        showSuccess('Login successful! Welcome back.');
        navigate('/dashboard');
      } else {
        showError(result.error || 'Login failed. Please check your credentials.');
      }
    } catch (error) {
      showError('An unexpected error occurred. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container-fluid d-flex align-items-center justify-content-center min-vh-100">
      <div className="row w-100">
        <div className="col-md-6 col-lg-4 mx-auto">
          <div className="custom-card p-4 fade-in">
            <div className="text-center mb-4">
              <div className="stats-icon primary mx-auto mb-3">
                <i className="fas fa-user-md"></i>
              </div>
              <h2 className="mb-2 text-primary fw-bold">Admin Portal</h2>
              <p className="text-muted">Sign in to access the Heart Disease Prediction System</p>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="mb-3">
                <label className="form-label-custom">
                  <i className="fas fa-user me-2"></i>Username
                </label>
                <input
                  type="text"
                  name="username"
                  value={formData.username}
                  onChange={handleChange}
                  className="form-control form-control-custom"
                  placeholder="Enter your username"
                  required
                  disabled={loading}
                />
              </div>

              <div className="mb-4">
                <label className="form-label-custom">
                  <i className="fas fa-lock me-2"></i>Password
                </label>
                <input
                  type="password"
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  className="form-control form-control-custom"
                  placeholder="Enter your password"
                  required
                  disabled={loading}
                />
              </div>

              <button
                type="submit"
                className="btn btn-custom-primary w-100 mb-3"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <div className="spinner-border spinner-border-sm me-2" role="status">
                      <span className="visually-hidden">Loading...</span>
                    </div>
                    Signing In...
                  </>
                ) : (
                  <>
                    <i className="fas fa-sign-in-alt me-2"></i>
                    Sign In to Admin Panel
                  </>
                )}
              </button>

              <div className="text-center">
                <p className="text-muted mb-0">
                  Are you a patient? 
                  <Link to="/user_login" className="text-decoration-none ms-1 fw-semibold">
                    Patient Login
                  </Link>
                </p>
              </div>
            </form>
          </div>

          {/* Features Section */}
          <div className="row mt-4">
            <div className="col-12">
              <div className="custom-card p-3">
                <h6 className="text-center mb-3 text-primary fw-semibold">Admin Features</h6>
                <div className="row text-center">
                  <div className="col-4">
                    <i className="fas fa-users text-primary mb-2 d-block"></i>
                    <small className="text-muted">Patient Management</small>
                  </div>
                  <div className="col-4">
                    <i className="fas fa-chart-line text-success mb-2 d-block"></i>
                    <small className="text-muted">Analytics</small>
                  </div>
                  <div className="col-4">
                    <i className="fas fa-file-medical text-info mb-2 d-block"></i>
                    <small className="text-muted">Reports</small>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;