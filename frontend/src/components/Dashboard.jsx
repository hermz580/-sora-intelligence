import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { Line, Doughnut, Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { toast } from 'react-toastify';
import { api } from '../services/api';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const DashboardContainer = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
  margin-bottom: 2rem;
`;

const Card = styled.div`
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
`;

const FullWidthCard = styled(Card)`
  grid-column: 1 / -1;
`;

const CardTitle = styled.h2`
  color: #333;
  margin-bottom: 1rem;
  font-size: 1.3rem;
  font-weight: 600;
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
`;

const StatCard = styled.div`
  background: rgba(255, 255, 255, 0.9);
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
`;

const StatValue = styled.div`
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 0.5rem;
`;

const StatLabel = styled.div`
  color: #666;
  font-size: 0.9rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const HealthIndicator = styled.div`
  display: inline-block;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  margin-right: 0.5rem;
  background: ${props => {
    switch (props.status) {
      case 'healthy': return '#4caf50';
      case 'error': return '#f44336';
      default: return '#ff9800';
    }
  }};
`;

const TrendingList = styled.ul`
  list-style: none;
  padding: 0;
`;

const TrendingItem = styled.li`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 0;
  border-bottom: 1px solid #eee;
  
  &:last-child {
    border-bottom: none;
  }
`;

const ThemeName = styled.span`
  font-weight: 500;
  color: #333;
`;

const ThemeStats = styled.span`
  color: #666;
  font-size: 0.9rem;
`;

const CreatorItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 0;
  border-bottom: 1px solid #eee;
  
  &:last-child {
    border-bottom: none;
  }
`;

const CreatorInfo = styled.div`
  display: flex;
  flex-direction: column;
`;

const CreatorHandle = styled.span`
  font-weight: 500;
  color: #333;
`;

const CreatorMeta = styled.span`
  color: #666;
  font-size: 0.8rem;
`;

const StatusBadge = styled.span`
  padding: 0.25rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
  background: ${props => {
    switch (props.status) {
      case 'accepted': return '#4caf50';
      case 'pending': return '#ff9800';
      case 'declined': return '#f44336';
      default: return '#9e9e9e';
    }
  }};
  color: white;
`;

function Dashboard({ healthStatus }) {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const response = await api.get('/dashboard/summary');
        setDashboardData(response.data);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        toast.error('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '400px',
        color: 'white',
        fontSize: '1.2rem'
      }}>
        Loading dashboard data...
      </div>
    );
  }

  if (!dashboardData) {
    return (
      <div style={{ 
        textAlign: 'center', 
        padding: '2rem',
        color: 'white'
      }}>
        No data available. Start by running the scraper to collect Sora content.
      </div>
    );
  }

  const { stats, trending_themes, top_creators } = dashboardData;

  // Mock data for charts
  const engagementData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    datasets: [
      {
        label: 'Average Engagement Rate',
        data: [0.05, 0.08, 0.12, 0.15, 0.18, 0.22],
        borderColor: '#667eea',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        tension: 0.4,
      },
    ],
  };

  const contentTypeData = {
    labels: ['Nature', 'Urban', 'Abstract', 'Animals', 'People', 'Technology'],
    datasets: [
      {
        data: [25, 20, 18, 15, 12, 10],
        backgroundColor: [
          '#667eea',
          '#764ba2',
          '#f093fb',
          '#f5576c',
          '#4facfe',
          '#43e97b',
        ],
      },
    ],
  };

  const creatorPerformanceData = {
    labels: top_creators?.slice(0, 8).map(c => c.handle) || [],
    datasets: [
      {
        label: 'Rank Score',
        data: top_creators?.slice(0, 8).map(c => c.rank_score) || [],
        backgroundColor: 'rgba(102, 126, 234, 0.8)',
      },
    ],
  };

  return (
    <div>
      <StatsGrid>
        <StatCard>
          <StatValue>{stats.total_videos.toLocaleString()}</StatValue>
          <StatLabel>Total Videos</StatLabel>
        </StatCard>
        <StatCard>
          <StatValue>{stats.total_creators.toLocaleString()}</StatValue>
          <StatLabel>Total Creators</StatLabel>
        </StatCard>
        <StatCard>
          <StatValue>{stats.total_outreach.toLocaleString()}</StatValue>
          <StatLabel>Outreach Sent</StatLabel>
        </StatCard>
        <StatCard>
          <StatValue>{stats.recent_videos}</StatValue>
          <StatLabel>New Videos (7d)</StatLabel>
        </StatCard>
      </StatsGrid>

      <DashboardContainer>
        <Card>
          <CardTitle>
            <HealthIndicator status={healthStatus} />
            System Health
          </CardTitle>
          <div style={{ padding: '1rem 0' }}>
            <p>API Status: {healthStatus === 'healthy' ? '✅ Online' : '❌ Error'}</p>
            <p>Last Updated: {new Date().toLocaleString()}</p>
            <p>Scraper: {stats.recent_videos > 0 ? '🟢 Active' : '🔴 Inactive'}</p>
          </div>
        </Card>

        <Card>
          <CardTitle>Recent Activity</CardTitle>
          <div style={{ padding: '1rem 0' }}>
            <p>New videos this week: {stats.recent_videos}</p>
            <p>Outreach sent this week: {stats.recent_outreach}</p>
            <p>Average response rate: 32%</p>
          </div>
        </Card>

        <FullWidthCard>
          <CardTitle>Engagement Trends</CardTitle>
          <div style={{ height: '300px' }}>
            <Line 
              data={engagementData} 
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: {
                    position: 'top',
                  },
                },
                scales: {
                  y: {
                    beginAtZero: true,
                    ticks: {
                      callback: function(value) {
                        return (value * 100).toFixed(0) + '%';
                      }
                    }
                  }
                }
              }} 
            />
          </div>
        </FullWidthCard>

        <Card>
          <CardTitle>Top Trending Themes</CardTitle>
          <TrendingList>
            {trending_themes?.map((theme, index) => (
              <TrendingItem key={index}>
                <ThemeName>{theme.theme}</ThemeName>
                <ThemeStats>
                  {theme.occurrences} videos • {theme.total_engagement} engagement
                </ThemeStats>
              </TrendingItem>
            ))}
          </TrendingList>
        </Card>

        <Card>
          <CardTitle>Content Type Distribution</CardTitle>
          <div style={{ height: '300px' }}>
            <Doughnut 
              data={contentTypeData} 
              options={{
                responsive: true,
                maintainAspectRatio: false,
              }} 
            />
          </div>
        </Card>

        <FullWidthCard>
          <CardTitle>Top Creators</CardTitle>
          <div style={{ height: '300px' }}>
            <Bar 
              data={creatorPerformanceData} 
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: {
                    display: false,
                  },
                },
                scales: {
                  y: {
                    beginAtZero: true,
                  }
                }
              }} 
            />
          </div>
        </FullWidthCard>

        <Card>
          <CardTitle>Creator Contact Status</CardTitle>
          <div>
            {top_creators?.slice(0, 10).map((creator, index) => (
              <CreatorItem key={index}>
                <CreatorInfo>
                  <CreatorHandle>@{creator.handle}</CreatorHandle>
                  <CreatorMeta>
                    {creator.total_videos} videos • Score: {creator.rank_score?.toFixed(1)}
                  </CreatorMeta>
                </CreatorInfo>
                <StatusBadge status={creator.contact_status}>
                  {creator.contact_status || 'not contacted'}
                </StatusBadge>
              </CreatorItem>
            ))}
          </div>
        </Card>

        <Card>
          <CardTitle>Quick Actions</CardTitle>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <button 
              style={{
                padding: '0.75rem 1.5rem',
                background: '#667eea',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '1rem'
              }}
              onClick={() => window.location.href = '/outreach'}
            >
              Send Outreach Messages
            </button>
            <button 
              style={{
                padding: '0.75rem 1.5rem',
                background: '#4caf50',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '1rem'
              }}
              onClick={() => window.location.href = '/creators'}
            >
              Browse Top Creators
            </button>
            <button 
              style={{
                padding: '0.75rem 1.5rem',
                background: '#ff9800',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '1rem'
              }}
              onClick={() => window.location.href = '/analytics'}
            >
              View Full Analytics
            </button>
          </div>
        </Card>
      </DashboardContainer>
    </div>
  );
}

export default Dashboard;