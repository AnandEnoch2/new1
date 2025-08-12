import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card } from 'react-bootstrap';
import { useQuery } from '@tanstack/react-query';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const AdminDashboard = () => {
  const [stats, setStats] = useState({
    total_patients: 0,
    total_tests: 0,
    high_risk_count: 0,
    low_risk_count: 0,
    recent_tests: []
  });

  const { data: dashboardData, isLoading, error } = useQuery({
    queryKey: ['adminDashboard'],
    queryFn: async () => {
      const response = await axios.get('/dashboard_data');
      return response.data;
    },
    onSuccess: (data) => {
      setStats(data);
    }
  });

  const riskDistributionData = [
    { name: 'Low Risk', value: stats.low_risk_count, color: '#37b24d' },
    { name: 'Moderate Risk', value: stats.total_tests - stats.high_risk_count - stats.low_risk_count, color: '#fd7e14' },
    { name: 'High Risk', value: stats.high_risk_count, color: '#fa5252' }
  ];

  const monthlyTestsData = stats.recent_tests?.slice(0, 6).map((test, index) => ({
    month: `Month ${index + 1}`,
    tests: Math.floor(Math.random() * 50) + 10 // Simulated monthly data
  })) || [];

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
          <h1 className="h2 mb-3 text-primary fw-bold">
            <i className="fas fa-tachometer-alt me-3"></i>
            Admin Dashboard
          </h1>
          <p className="text-muted">Welcome to the Heart Disease Prediction System administration panel</p>
        </Col>
      </Row>

      {/* Statistics Cards */}
      <Row className="mb-4">
        <Col lg={3} md={6} className="mb-3">
          <Card className="stats-card">
            <div className="stats-icon primary">
              <i className="fas fa-users"></i>
            </div>
            <h3 className="fw-bold text-primary">{stats.total_patients}</h3>
            <p className="text-muted mb-0">Total Patients</p>
            <small className="text-success">
              <i className="fas fa-arrow-up me-1"></i>
              Active in system
            </small>
          </Card>
        </Col>
        
        <Col lg={3} md={6} className="mb-3">
          <Card className="stats-card">
            <div className="stats-icon info">
              <i className="fas fa-stethoscope"></i>
            </div>
            <h3 className="fw-bold text-info">{stats.total_tests}</h3>
            <p className="text-muted mb-0">Total Assessments</p>
            <small className="text-info">
              <i className="fas fa-chart-line me-1"></i>
              Completed tests
            </small>
          </Card>
        </Col>
        
        <Col lg={3} md={6} className="mb-3">
          <Card className="stats-card">
            <div className="stats-icon success">
              <i className="fas fa-heart"></i>
            </div>
            <h3 className="fw-bold text-success">{stats.low_risk_count}</h3>
            <p className="text-muted mb-0">Low Risk Patients</p>
            <small className="text-success">
              <i className="fas fa-check-circle me-1"></i>
              Healthy assessments
            </small>
          </Card>
        </Col>
        
        <Col lg={3} md={6} className="mb-3">
          <Card className="stats-card">
            <div className="stats-icon danger">
              <i className="fas fa-exclamation-triangle"></i>
            </div>
            <h3 className="fw-bold text-danger">{stats.high_risk_count}</h3>
            <p className="text-muted mb-0">High Risk Patients</p>
            <small className="text-danger">
              <i className="fas fa-alert-triangle me-1"></i>
              Require attention
            </small>
          </Card>
        </Col>
      </Row>

      {/* Charts Row */}
      <Row className="mb-4">
        <Col lg={8} className="mb-3">
          <Card className="custom-card p-4">
            <h5 className="fw-semibold mb-4">
              <i className="fas fa-chart-bar me-2 text-primary"></i>
              Monthly Assessment Trends
            </h5>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={monthlyTestsData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e9ecef" />
                <XAxis dataKey="month" tick={{ fill: '#6c757d' }} />
                <YAxis tick={{ fill: '#6c757d' }} />
                <Tooltip 
                  contentStyle={{
                    backgroundColor: '#fff',
                    border: '1px solid #e9ecef',
                    borderRadius: '8px',
                    boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
                  }}
                />
                <Bar dataKey="tests" fill="url(#colorGradient)" radius={[4, 4, 0, 0]} />
                <defs>
                  <linearGradient id="colorGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#4c6ef5" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#364fc7" stopOpacity={0.6}/>
                  </linearGradient>
                </defs>
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        
        <Col lg={4} className="mb-3">
          <Card className="custom-card p-4">
            <h5 className="fw-semibold mb-4">
              <i className="fas fa-chart-pie me-2 text-success"></i>
              Risk Distribution
            </h5>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={riskDistributionData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {riskDistributionData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{
                    backgroundColor: '#fff',
                    border: '1px solid #e9ecef',
                    borderRadius: '8px',
                    boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="mt-3">
              {riskDistributionData.map((item, index) => (
                <div key={index} className="d-flex align-items-center mb-2">
                  <div 
                    className="rounded me-2" 
                    style={{ 
                      width: '12px', 
                      height: '12px', 
                      backgroundColor: item.color 
                    }}
                  ></div>
                  <small className="text-muted">{item.name}: {item.value}</small>
                </div>
              ))}
            </div>
          </Card>
        </Col>
      </Row>

      {/* Recent Activity */}
      <Row>
        <Col>
          <Card className="custom-card">
            <Card.Header className="bg-light border-0 py-3">
              <h5 className="fw-semibold mb-0">
                <i className="fas fa-clock me-2 text-warning"></i>
                Recent Assessments
              </h5>
            </Card.Header>
            <Card.Body className="p-0">
              {stats.recent_tests && stats.recent_tests.length > 0 ? (
                <div className="table-responsive">
                  <table className="table table-custom mb-0">
                    <thead>
                      <tr>
                        <th>Patient</th>
                        <th>Date</th>
                        <th>Risk Level</th>
                        <th>Probability</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {stats.recent_tests.slice(0, 5).map((test, index) => (
                        <tr key={index}>
                          <td>
                            <div className="d-flex align-items-center">
                              <div className="stats-icon primary me-3" style={{ width: '40px', height: '40px', fontSize: '1rem' }}>
                                <i className="fas fa-user"></i>
                              </div>
                              <div>
                                <div className="fw-semibold">Patient #{test.id}</div>
                                <small className="text-muted">Age: {test.age}</small>
                              </div>
                            </div>
                          </td>
                          <td>
                            <div className="text-muted">
                              {new Date(test.test_date_str).toLocaleDateString()}
                            </div>
                            <small className="text-muted">
                              {new Date(test.test_date_str).toLocaleTimeString()}
                            </small>
                          </td>
                          <td>
                            <span className={`badge badge-custom ${
                              test.risk_level === 'Low' ? 'badge-low' :
                              test.risk_level === 'Moderate' ? 'badge-moderate' : 'badge-high'
                            }`}>
                              {test.risk_level} Risk
                            </span>
                          </td>
                          <td>
                            <div className="fw-semibold">{(test.risk_probability * 100).toFixed(1)}%</div>
                            <small className="text-muted">Confidence: {(test.confidence * 100).toFixed(1)}%</small>
                          </td>
                          <td>
                            <button className="btn btn-custom-primary btn-sm me-2">
                              <i className="fas fa-eye"></i>
                            </button>
                            <button className="btn btn-custom-secondary btn-sm">
                              <i className="fas fa-download"></i>
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <div className="text-center py-5">
                  <i className="fas fa-chart-line fa-3x text-muted mb-3"></i>
                  <h5>No Recent Assessments</h5>
                  <p className="text-muted">Start conducting patient assessments to see recent activity here.</p>
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default AdminDashboard;