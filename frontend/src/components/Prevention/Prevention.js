import React from 'react';
import { Container, Row, Col, Card } from 'react-bootstrap';

const Prevention = () => {
  return (
    <Container fluid className="py-4 fade-in">
      <Row className="mb-4">
        <Col>
          <h1 className="h2 mb-3 text-success fw-bold">
            <i className="fas fa-shield-alt me-3"></i>
            Heart Disease Prevention
          </h1>
          <p className="text-muted">Comprehensive guide to maintaining cardiovascular health</p>
        </Col>
      </Row>
      
      <Row>
        <Col lg={4} className="mb-4">
          <Card className="custom-card h-100">
            <Card.Body className="text-center p-4">
              <div className="stats-icon success mx-auto mb-3">
                <i className="fas fa-heartbeat"></i>
              </div>
              <h5 className="fw-semibold">Lifestyle Changes</h5>
              <p className="text-muted">Regular exercise, balanced diet, and stress management are key to heart health.</p>
            </Card.Body>
          </Card>
        </Col>
        
        <Col lg={4} className="mb-4">
          <Card className="custom-card h-100">
            <Card.Body className="text-center p-4">
              <div className="stats-icon warning mx-auto mb-3">
                <i className="fas fa-utensils"></i>
              </div>
              <h5 className="fw-semibold">Nutrition Tips</h5>
              <p className="text-muted">Focus on fruits, vegetables, whole grains, and limit saturated fats and sodium.</p>
            </Card.Body>
          </Card>
        </Col>
        
        <Col lg={4} className="mb-4">
          <Card className="custom-card h-100">
            <Card.Body className="text-center p-4">
              <div className="stats-icon info mx-auto mb-3">
                <i className="fas fa-running"></i>
              </div>
              <h5 className="fw-semibold">Exercise Guidelines</h5>
              <p className="text-muted">Aim for 150 minutes of moderate aerobic activity per week.</p>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default Prevention;