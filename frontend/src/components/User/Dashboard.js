import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card, Button } from 'react-bootstrap';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const UserDashboard = () => {
  const [stats, setStats] = useState({
    total_tests: 0,
    latest_test: null,
    risk_trend: [],
    last_test_date: null
  });

  const { data: dashboardData, isLoading } = useQuery({
    queryKey: ['userDashboard'],
    queryFn: async () => {
      const response = await axios.get('/user_dashboard_data');
      return response.data;
    },
    onSuccess: (data) => {
      setStats(data);
    }
  });

  const getRiskColor = (riskLevel) => {
    switch (riskLevel) {
      case 'Low': return 'success';
      case 'Moderate': return 'warning';
      case 'High': return 'danger';
      default: return 'secondary';
    }
  };

  const getRiskIcon = (riskLevel) => {
    switch (riskLevel) {
      case 'Low': return 'fas fa-check-circle';
      case 'Moderate': return 'fas fa-exclamation-triangle';
      case 'High': return 'fas fa-exclamation-circle';
      default: return 'fas fa-question-circle';
    }
  };

  if (isLoading) {
    return (
      <Container fluid className="py-4">
        <div className="d-flex justify-content-center align-items-center" style={{ minHeight: '400px' }}>
          <div className="spinner-custom"></div>
        </div>
      </Container>
    );
  }

  return (
    <Container fluid className="py-4 fade-in">
      <Row className="mb-4">
        <Col>
          <h1 className="h2 mb-3 text-success fw-bold">
            <i className="fas fa-home me-3"></i>
            Your Health Dashboard
          </h1>
          <p className="text-muted">Track your heart health assessments and stay informed about your cardiovascular wellness</p>
        </Col>
      </Row>

      {/* Quick Stats */}
      <Row className="mb-4">
        <Col lg={4} md={6} className="mb-3">
          <Card className="stats-card">
            <div className="stats-icon success">
              <i className="fas fa-heartbeat"></i>
            </div>
            <h3 className="fw-bold text-success">{stats.total_tests}</h3>
            <p className="text-muted mb-0">Total Assessments</p>
            <small className="text-success">
              <i className="fas fa-chart-line me-1"></i>
              Health evaluations completed
            </small>
          </Card>
        </Col>
        
        <Col lg={4} md={6} className="mb-3">
          <Card className="stats-card">
            <div className="stats-icon info">
              <i className="fas fa-calendar-check"></i>
            </div>
            <h3 className="fw-bold text-info">
              {stats.last_test_date ? new Date(stats.last_test_date).toLocaleDateString() : 'None'}
            </h3>
            <p className="text-muted mb-0">Latest Assessment</p>
            <small className="text-info">
              <i className="fas fa-clock me-1"></i>
              Most recent evaluation
            </small>
          </Card>
        </Col>
        
        <Col lg={4} md={12} className="mb-3">
          <Card className="stats-card">
            <div className={`stats-icon ${getRiskColor(stats.latest_test?.risk_level).replace('success', 'success').replace('warning', 'warning').replace('danger', 'danger')}`}>
              <i className={getRiskIcon(stats.latest_test?.risk_level)}></i>
            </div>
            <h3 className={`fw-bold text-${getRiskColor(stats.latest_test?.risk_level)}`}>
              {stats.latest_test?.risk_level || 'No Data'}
            </h3>
            <p className="text-muted mb-0">Current Risk Level</p>
            <small className={`text-${getRiskColor(stats.latest_test?.risk_level)}`}>
              <i className="fas fa-shield-alt me-1"></i>
              {stats.latest_test ? `${(stats.latest_test.risk_probability * 100).toFixed(1)}% probability` : 'Take first assessment'}
            </small>
          </Card>
        </Col>
      </Row>

      {/* Main Content */}
      <Row className="mb-4">
        <Col lg={8} className="mb-3">
          {stats.risk_trend && stats.risk_trend.length > 0 ? (
            <Card className="custom-card p-4">
              <h5 className="fw-semibold mb-4">
                <i className="fas fa-chart-line me-2 text-primary"></i>
                Your Health Trend
              </h5>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={stats.risk_trend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e9ecef" />
                  <XAxis dataKey="date" tick={{ fill: '#6c757d' }} />
                  <YAxis tick={{ fill: '#6c757d' }} domain={[0, 100]} />
                  <Tooltip 
                    contentStyle={{
                      backgroundColor: '#fff',
                      border: '1px solid #e9ecef',
                      borderRadius: '8px',
                      boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
                    }}
                    formatter={(value) => [`${value}%`, 'Risk Probability']}
                  />
                  <Line 
                    type="monotone" 
                    dataKey="risk_probability" 
                    stroke="#37b24d" 
                    strokeWidth={3}
                    dot={{ fill: '#37b24d', strokeWidth: 2, r: 5 }}
                    activeDot={{ r: 6, fill: '#37b24d' }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          ) : (
            <Card className="custom-card p-5 text-center">
              <i className="fas fa-chart-line fa-4x text-muted mb-4"></i>
              <h4 className="mb-3">No Health Data Yet</h4>
              <p className="text-muted mb-4">Start tracking your heart health by taking your first assessment. Regular evaluations help monitor your cardiovascular wellness over time.</p>
              <Link to="/user_predict" className="btn btn-custom-success btn-lg">
                <i className="fas fa-stethoscope me-2"></i>
                Take First Assessment
              </Link>
            </Card>
          )}
        </Col>
        
        <Col lg={4} className="mb-3">
          <Card className="custom-card p-4 mb-3">
            <h5 className="fw-semibold mb-3">
              <i className="fas fa-tasks me-2 text-info"></i>
              Quick Actions
            </h5>
            <div className="d-grid gap-2">
              <Link to="/user_predict" className="btn btn-custom-success">
                <i className="fas fa-heartbeat me-2"></i>
                New Assessment
              </Link>
              <Link to="/user_reports" className="btn btn-custom-primary">
                <i className="fas fa-file-medical me-2"></i>
                View Reports
              </Link>
              <Button variant="outline-info" className="text-start">
                <i className="fas fa-download me-2"></i>
                Download Latest Report
              </Button>
            </div>
          </Card>
          
          <Card className="custom-card p-4">
            <h5 className="fw-semibold mb-3">
              <i className="fas fa-lightbulb me-2 text-warning"></i>
              Health Tips
            </h5>
            <div className="small text-muted">
              <div className="mb-3 p-3 bg-light rounded">
                <strong className="text-success">💚 Heart-Healthy Diet</strong>
                <p className="mb-0 mt-1">Include fruits, vegetables, whole grains, and lean proteins in your daily meals.</p>
              </div>
              <div className="mb-3 p-3 bg-light rounded">
                <strong className="text-info">🏃 Regular Exercise</strong>
                <p className="mb-0 mt-1">Aim for 150 minutes of moderate aerobic activity per week.</p>
              </div>
              <div className="p-3 bg-light rounded">
                <strong className="text-primary">😴 Quality Sleep</strong>
                <p className="mb-0 mt-1">Get 7-9 hours of quality sleep each night for optimal heart health.</p>
              </div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Latest Assessment Summary */}
      {stats.latest_test && (
        <Row>
          <Col>
            <Card className="custom-card">
              <Card.Header className="bg-light border-0 py-3">
                <h5 className="fw-semibold mb-0">
                  <i className="fas fa-stethoscope me-2 text-success"></i>
                  Latest Assessment Summary
                </h5>
              </Card.Header>
              <Card.Body>
                <Row>
                  <Col md={6}>
                    <h6 className="text-muted mb-3">Assessment Details</h6>
                    <table className="table table-borderless">
                      <tbody>
                        <tr>
                          <td className="fw-semibold">Date:</td>
                          <td>{new Date(stats.latest_test.test_date_str).toLocaleDateString()}</td>
                        </tr>
                        <tr>
                          <td className="fw-semibold">Risk Level:</td>
                          <td>
                            <span className={`badge badge-custom badge-${getRiskColor(stats.latest_test.risk_level).replace('success', 'low').replace('warning', 'moderate').replace('danger', 'high')}`}>
                              {stats.latest_test.risk_level} Risk
                            </span>
                          </td>
                        </tr>
                        <tr>
                          <td className="fw-semibold">Probability:</td>
                          <td>{(stats.latest_test.risk_probability * 100).toFixed(1)}%</td>
                        </tr>
                        <tr>
                          <td className="fw-semibold">Confidence:</td>
                          <td>{(stats.latest_test.confidence * 100).toFixed(1)}%</td>
                        </tr>
                      </tbody>
                    </table>
                  </Col>
                  <Col md={6}>
                    <h6 className="text-muted mb-3">Key Metrics</h6>
                    <table className="table table-borderless">
                      <tbody>
                        <tr>
                          <td className="fw-semibold">Age:</td>
                          <td>{stats.latest_test.age}</td>
                        </tr>
                        <tr>
                          <td className="fw-semibold">Blood Pressure:</td>
                          <td>{stats.latest_test.resting_bp} mmHg</td>
                        </tr>
                        <tr>
                          <td className="fw-semibold">Cholesterol:</td>
                          <td>{stats.latest_test.cholesterol} mg/dl</td>
                        </tr>
                        <tr>
                          <td className="fw-semibold">Max Heart Rate:</td>
                          <td>{stats.latest_test.max_hr} bpm</td>
                        </tr>
                      </tbody>
                    </table>
                  </Col>
                </Row>
                <div className="text-center mt-3">
                  <Link to="/user_reports" className="btn btn-custom-primary me-2">
                    <i className="fas fa-file-medical me-2"></i>
                    View Full Report
                  </Link>
                  <Button variant="outline-success">
                    <i className="fas fa-download me-2"></i>
                    Download PDF
                  </Button>
                </div>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      )}
    </Container>
  );
};

export default UserDashboard;