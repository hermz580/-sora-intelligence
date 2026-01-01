import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import styled from 'styled-components';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

import Dashboard from './components/Dashboard';
import Videos from './components/Videos';
import Creators from './components/Creators';
import Outreach from './components/Outreach';
import Analytics from './components/Analytics';
import { api } from './services/api';

const AppContainer = styled.div`
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
`;

const Header = styled.header`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 1rem 2rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
`;

const Nav = styled.nav`
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
`;

const Logo = styled.h1`
  color: white;
  margin: 0;
  font-size: 1.5rem;
  font-weight: 600;
`;

const NavLinks = styled.div`
  display: flex;
  gap: 2rem;
`;

const NavLink = styled(Link)`
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  transition: all 0.3s ease;
  
  &:hover {
    background: rgba(255, 255, 255, 0.2);
  }
  
  &.active {
    background: rgba(255, 255, 255, 0.3);
  }
`;

const MainContent = styled.main`
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
`;

const LoadingSpinner = styled.div`
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
  color: white;
  font-size: 1.2rem;
`;

function App() {
  const [loading, setLoading] = useState(true);
  const [healthStatus, setHealthStatus] = useState(null);

  useEffect(() => {
    // Check API health on app load
    const checkHealth = async () => {
      try {
        const response = await api.get('/health');
        setHealthStatus(response.data.status);
      } catch (error) {
        console.error('Health check failed:', error);
        setHealthStatus('error');
      } finally {
        setLoading(false);
      }
    };

    checkHealth();
  }, []);

  if (loading) {
    return (
      <AppContainer>
        <LoadingSpinner>Loading Sora Intelligence Dashboard...</LoadingSpinner>
      </AppContainer>
    );
  }

  return (
    <Router>
      <AppContainer>
        <Header>
          <Nav>
            <Logo>Sora Intelligence</Logo>
            <NavLinks>
              <NavLink to="/">Dashboard</NavLink>
              <NavLink to="/videos">Videos</NavLink>
              <NavLink to="/creators">Creators</NavLink>
              <NavLink to="/outreach">Outreach</NavLink>
              <NavLink to="/analytics">Analytics</NavLink>
            </NavLinks>
          </Nav>
        </Header>

        <MainContent>
          <Routes>
            <Route path="/" element={<Dashboard healthStatus={healthStatus} />} />
            <Route path="/videos" element={<Videos />} />
            <Route path="/creators" element={<Creators />} />
            <Route path="/outreach" element={<Outreach />} />
            <Route path="/analytics" element={<Analytics />} />
          </Routes>
        </MainContent>

        <ToastContainer
          position="top-right"
          autoClose={3000}
          hideProgressBar={false}
          newestOnTop={false}
          closeOnClick
          rtl={false}
          pauseOnFocusLoss
          draggable
          pauseOnHover
        />
      </AppContainer>
    </Router>
  );
}

export default App;