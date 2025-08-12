import React, { useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { useNavigate, Link } from 'react-router-dom';

const UserLogin = () => {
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
      const result = await login(formData.username, formData.password, 'user');
      
      if (result.success) {
        showSuccess('Welcome! You are now logged in.');
        navigate('/user_dashboard');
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
              <div className="stats-icon success mx-auto mb-3">
                <i className="fas fa-heartbeat"></i>
              </div>
              <h2 className="mb-2 text-success fw-bold">Patient Portal</h2>
              <p className="text-muted">Access your heart health assessments and reports</p>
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
                className="btn btn-custom-success w-100 mb-3"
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
                    Access Patient Portal
                  </>
                )}
              </button>

              <div className="text-center">
                <p className="text-muted mb-0">
                  Healthcare provider? 
                  <Link to="/login" className="text-decoration-none ms-1 fw-semibold">
                    Admin Login
                  </Link>
                </p>
              </div>
            </form>
          </div>

          {/* Features Section */}
          <div className="row mt-4">
            <div className="col-12">
              <div className="custom-card p-3">
                <h6 className="text-center mb-3 text-success fw-semibold">Patient Features</h6>
                <div className="row text-center">
                  <div className="col-4">
                    <i className="fas fa-stethoscope text-success mb-2 d-block"></i>
                    <small className="text-muted">Health Assessment</small>
                  </div>
                  <div className="col-4">
                    <i className="fas fa-chart-bar text-info mb-2 d-block"></i>
                    <small className="text-muted">Health Reports</small>
                  </div>
                  <div className="col-4">
                    <i className="fas fa-shield-alt text-warning mb-2 d-block"></i>
                    <small className="text-muted">Prevention Tips</small>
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

export default UserLogin;