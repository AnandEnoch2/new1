import React from 'react';
import { Navbar, Nav, Container, Dropdown } from 'react-bootstrap';
import { useAuth } from '../../context/AuthContext';
import { useNavigate, Link } from 'react-router-dom';

const CustomNavbar = () => {
  const { user, role, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
  };

  const getNavLinks = () => {
    if (!isAuthenticated) return null;

    if (role === 'admin') {
      return (
        <>
          <Nav.Link as={Link} to="/dashboard" className="nav-link-custom">
            <i className="fas fa-tachometer-alt me-2"></i>Dashboard
          </Nav.Link>
          <Nav.Link as={Link} to="/patients" className="nav-link-custom">
            <i className="fas fa-users me-2"></i>Patients
          </Nav.Link>
          <Nav.Link as={Link} to="/prediction" className="nav-link-custom">
            <i className="fas fa-stethoscope me-2"></i>Assessment
          </Nav.Link>
          <Nav.Link as={Link} to="/admin_reports" className="nav-link-custom">
            <i className="fas fa-chart-line me-2"></i>Reports
          </Nav.Link>
          <Nav.Link as={Link} to="/prevention" className="nav-link-custom">
            <i className="fas fa-shield-alt me-2"></i>Prevention
          </Nav.Link>
        </>
      );
    } else if (role === 'user') {
      return (
        <>
          <Nav.Link as={Link} to="/user_dashboard" className="nav-link-custom">
            <i className="fas fa-home me-2"></i>Dashboard
          </Nav.Link>
          <Nav.Link as={Link} to="/user_predict" className="nav-link-custom">
            <i className="fas fa-heartbeat me-2"></i>Health Assessment
          </Nav.Link>
          <Nav.Link as={Link} to="/user_reports" className="nav-link-custom">
            <i className="fas fa-file-medical me-2"></i>My Reports
          </Nav.Link>
        </>
      );
    }
  };

  const getUserDropdown = () => {
    if (!isAuthenticated) return null;

    const userDisplayName = user?.username || 'User';
    const roleDisplay = role === 'admin' ? 'Administrator' : 'Patient';
    const iconClass = role === 'admin' ? 'fas fa-user-shield' : 'fas fa-user';

    return (
      <Dropdown align="end">
        <Dropdown.Toggle variant="link" className="nav-link-custom text-decoration-none border-0 bg-transparent">
          <i className={`${iconClass} me-2`}></i>
          {userDisplayName}
          <span className="badge badge-custom ms-2 opacity-75">{roleDisplay}</span>
        </Dropdown.Toggle>

        <Dropdown.Menu className="shadow border-0" style={{ borderRadius: '8px' }}>
          <Dropdown.Item disabled className="text-muted small">
            <i className="fas fa-info-circle me-2"></i>
            Logged in as {roleDisplay}
          </Dropdown.Item>
          <Dropdown.Divider />
          <Dropdown.Item onClick={handleLogout} className="text-danger">
            <i className="fas fa-sign-out-alt me-2"></i>
            Sign Out
          </Dropdown.Item>
        </Dropdown.Menu>
      </Dropdown>
    );
  };

  return (
    <Navbar expand="lg" className="navbar-custom shadow-sm">
      <Container fluid>
        <Navbar.Brand as={Link} to="/" className="navbar-brand-custom">
          <i className="fas fa-heartbeat me-2"></i>
          Heart Health AI
        </Navbar.Brand>

        <Navbar.Toggle aria-controls="basic-navbar-nav" />
        
        <Navbar.Collapse id="basic-navbar-nav">
          <Nav className="me-auto">
            {getNavLinks()}
          </Nav>
          
          <Nav>
            {isAuthenticated ? (
              getUserDropdown()
            ) : (
              <>
                <Nav.Link as={Link} to="/login" className="nav-link-custom">
                  <i className="fas fa-user-md me-2"></i>Admin Login
                </Nav.Link>
                <Nav.Link as={Link} to="/user_login" className="nav-link-custom">
                  <i className="fas fa-user me-2"></i>Patient Login
                </Nav.Link>
              </>
            )}
          </Nav>
        </Navbar.Collapse>
      </Container>
    </Navbar>
  );
};

export default CustomNavbar;