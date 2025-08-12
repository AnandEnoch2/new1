import React from 'react';
import { Container, Row, Col, Card } from 'react-bootstrap';

const AdminReports = () => {
  return (
    <Container fluid className="py-4 fade-in">
      <Row className="mb-4">
        <Col>
          <h1 className="h2 mb-3 text-primary fw-bold">
            <i className="fas fa-chart-line me-3"></i>
            Admin Reports
          </h1>
          <p className="text-muted">Comprehensive reporting and analytics dashboard</p>
        </Col>
      </Row>
      
      <Row>
        <Col>
          <Card className="custom-card p-5 text-center">
            <i className="fas fa-chart-bar fa-4x text-primary mb-4"></i>
            <h3>Admin Reports Dashboard</h3>
            <p className="text-muted">Detailed patient reports and analytics will be available here.</p>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default AdminReports;