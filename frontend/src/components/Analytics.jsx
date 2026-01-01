import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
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

const AnalyticsContainer = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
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
  margin-bottom: 1.5rem;
  font-size: 1.5rem;
  font-weight: 600;
`;

const MetricsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
`;

const MetricCard = styled.div`
  background: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
  transition: all 0.2s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  }
`;

const MetricValue = styled.div`
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 0.5rem;
`;

const MetricLabel = styled.div`
  color: #666;
  font-size: 0.9rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const TrendingList = styled.div`
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
`;

const TrendingItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  background: #f9f9f9;
  border-radius: 8px;
  border-left: 4px solid #667eea;
  
  &:hover {
    background: #f0f0f0;
  }
`;

const ThemeName = styled.span`
  font-weight: 500;
  color: #333;
  font-size: 1rem;
`;

const ThemeStats = styled.div`
  display: flex;
  gap: 1rem;
  font-size: 0.9rem;
  color: #666;
`;

const ViralVideoCard = styled.div`
  background: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 1rem;
  margin-bottom: 1rem;
  transition: all 0.2s ease;
  
  &:hover {
    background: #f0f0f0;
    transform: translateY(-2px);
  }
`;

const VideoTitle = styled.h4`
  margin: 0 0 0.5rem 0;
  color: #333;
  font-size: 1rem;
`;

const VideoMeta = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: #666;
`;

const CreatorHandle = styled.span`
  font-weight: 500;
  color: #667eea;
`;

const EngagementRate = styled.span`
  font-weight: 600;
  color: #4caf50;
`;

const VideoUrl = styled.a`
  color: #667eea;
  text-decoration: none;
  font-size: 0.9rem;
  
  &:hover {
    text-decoration: underline;
  }
`;

const PromptText = styled.div`
  background: #fff;
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: 0.75rem;
  margin-top: 0.5rem;
  font-size: 0.9rem;
  color: #333;
  font-style: italic;
`;

const AspectRatioGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
`;

const AspectRatioCard = styled.div`
  background: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 1rem;
  text-align: center;
`;

const AspectRatioValue = styled.div`
  font-size: 1.5rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 0.25rem;
`;

const AspectRatioStats = styled.div`
  font-size: 0.9rem;
  color: #666;
`;

const LoadingSpinner = styled.div`
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
  color: #666;
`;

function Analytics() {
  const [analyticsData, setAnalyticsData] = useState(null);
  const [viralVideos, setViralVideos] = useState([]);
  const [trends, setTrends] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
    fetchViralContent();
    fetchTrends();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const response = await api.get('/analytics/summary');
      setAnalyticsData(response.data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
      toast.error('Failed to load analytics data');
    }
  };

  const fetchViralContent = async () => {
    try {
      const response = await api.get('/analytics/viral?threshold=90');
      setViralVideos(response.data.viral_videos || []);
    } catch (error) {
      console.error('Error fetching viral content:', error);
      toast.error('Failed to load viral content');
    }
  };

  const fetchTrends = async () => {
    try {
      const response = await api.get('/analytics/trends');
      setTrends(response.data);
    } catch (error) {
      console.error('Error fetching trends:', error);
      toast.error('Failed to load trends');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '400px',
        color: '#666',
        fontSize: '1.2rem'
      }}>
        Loading analytics data...
      </div>
    );
  }

  if (!analyticsData) {
    return (
      <div style={{ 
        textAlign: 'center', 
        padding: '3rem',
        color: '#666'
      }}>
        No analytics data available. Start collecting data to see insights.
      </div>
    );
  }

  const { metrics, trending_themes, aspect_ratio_trends } = analyticsData;

  // Mock data for engagement over time
  const engagementTrendData = {
    labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6'],
    datasets: [
      {
        label: 'Average Engagement Rate',
        data: [0.08, 0.12, 0.15, 0.18, 0.22, 0.25],
        borderColor: '#667eea',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        tension: 0.4,
      },
      {
        label: 'Top 10% Threshold',
        data: [0.15, 0.20, 0.25, 0.30, 0.35, 0.40],
        borderColor: '#4caf50',
        backgroundColor: 'rgba(76, 175, 80, 0.1)',
        tension: 0.4,
      },
    ],
  };

  // Content type distribution
  const contentTypeData = {
    labels: trending_themes?.slice(0, 6).map(t => t.theme) || ['Nature', 'Urban', 'Abstract', 'Animals', 'People', 'Technology'],
    datasets: [
      {
        data: trending_themes?.slice(0, 6).map(t => t.occurrences) || [25, 20, 18, 15, 12, 10],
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

  // Aspect ratio performance
  const aspectRatioData = {
    labels: aspect_ratio_trends?.map(ar => ar.aspect_ratio) || ['16:9', '9:16', '1:1', '4:3'],
    datasets: [
      {
        label: 'Engagement Rate',
        data: aspect_ratio_trends?.map(ar => ar.engagement_rate) || [0.12, 0.18, 0.08, 0.10],
        backgroundColor: 'rgba(102, 126, 234, 0.8)',
      },
    ],
  };

  return (
    <AnalyticsContainer>
      <FullWidthCard>
        <CardTitle>Overview Metrics</CardTitle>
        <MetricsGrid>
          <MetricCard>
            <MetricValue>{metrics.total_videos?.toLocaleString() || '0'}</MetricValue>
            <MetricLabel>Total Videos</MetricLabel>
          </MetricCard>
          <MetricCard>
            <MetricValue>{(metrics.avg_engagement_rate * 100)?.toFixed(1) || '0.0'}%</MetricValue>
            <MetricLabel>Avg Engagement</MetricLabel>
          </MetricCard>
          <MetricCard>
            <MetricValue>{(metrics.median_engagement_rate * 100)?.toFixed(1) || '0.0'}%</MetricValue>
            <MetricLabel>Median Engagement</MetricLabel>
          </MetricCard>
          <MetricCard>
            <MetricValue>{(metrics.top_engagement_rate * 100)?.toFixed(1) || '0.0'}%</MetricValue>
            <MetricLabel>Top 10% Threshold</MetricLabel>
          </MetricCard>
          <MetricCard>
            <MetricValue>{metrics.total_views?.toLocaleString() || '0'}</MetricValue>
            <MetricLabel>Total Views</MetricLabel>
          </MetricCard>
          <MetricCard>
            <MetricValue>{(metrics.engagement_rate_std * 100)?.toFixed(2) || '0.00'}%</MetricValue>
            <MetricLabel>Engagement Std Dev</MetricLabel>
          </MetricCard>
        </MetricsGrid>
      </FullWidthCard>

      <FullWidthCard>
        <CardTitle>Engagement Trends</CardTitle>
        <div style={{ height: '400px' }}>
          <Line 
            data={engagementTrendData} 
            options={{
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Engagement Rate Over Time',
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
        <CardTitle>Trending Themes</CardTitle>
        <TrendingList>
          {trending_themes?.map((theme, index) => (
            <TrendingItem key={index}>
              <ThemeName>{theme.theme}</ThemeName>
              <ThemeStats>
                <span>{theme.occurrences} videos</span>
                <span>{theme.total_engagement} engagement</span>
                <span>{(theme.avg_engagement_rate * 100)?.toFixed(1)}% avg</span>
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
              plugins: {
                legend: {
                  position: 'bottom',
                },
              },
            }} 
          />
        </div>
      </Card>

      <Card>
        <CardTitle>Aspect Ratio Performance</CardTitle>
        <div style={{ height: '300px' }}>
          <Bar 
            data={aspectRatioData} 
            options={{
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Engagement Rate by Aspect Ratio',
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
      </Card>

      <FullWidthCard>
        <CardTitle>Viral Content Analysis (Top 10%)</CardTitle>
        {viralVideos.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: '#666' }}>
            No viral content found. Check back after more data is collected.
          </div>
        ) : (
          viralVideos.slice(0, 10).map((video, index) => (
            <ViralVideoCard key={index}>
              <VideoTitle>{video.title || 'Untitled Video'}</VideoTitle>
              <VideoMeta>
                <CreatorHandle>@{video.creator_handle || 'Unknown'}</CreatorHandle>
                <div>
                  <span style={{ marginRight: '1rem' }}>
                    {video.view_count?.toLocaleString()} views
                  </span>
                  <EngagementRate>
                    {(video.engagement_rate * 100)?.toFixed(2)}% engagement
                  </EngagementRate>
                </div>
              </VideoMeta>
              {video.url && (
                <VideoUrl href={video.url} target="_blank" rel="noopener noreferrer">
                  View Original Video
                </VideoUrl>
              )}
              {video.prompt && (
                <PromptText>
                  <strong>Prompt:</strong> {video.prompt}
                </PromptText>
              )}
            </ViralVideoCard>
          ))
        )}
      </FullWidthCard>

      {trends && trends.prompt_analysis && (
        <FullWidthCard>
          <CardTitle>Prompt Analysis</CardTitle>
          <div style={{ display: 'grid', 'gridTemplateColumns': '1fr 1fr', gap: '2rem' }}>
            <div>
              <h4 style={{ marginBottom: '1rem', color: '#333' }}>Common Prompt Patterns</h4>
              <div style={{ marginBottom: '1rem' }}>
                <strong>Average Length:</strong> {trends.prompt_analysis.avg_prompt_length?.toFixed(1)} words
              </div>
              <div style={{ marginBottom: '1rem' }}>
                <strong>Median Length:</strong> {trends.prompt_analysis.median_prompt_length?.toFixed(1)} words
              </div>
              <div>
                <strong>Total Analyzed:</strong> {trends.prompt_analysis.total_prompts_analyzed} prompts
              </div>
            </div>
            <div>
              <h4 style={{ marginBottom: '1rem', color: '#333' }}>Popular Technical Terms</h4>
              {trends.prompt_analysis.technical_terms && Object.entries(trends.prompt_analysis.technical_terms).slice(0, 10).map(([term, count]) => (
                <div key={term} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.25rem 0' }}>
                  <span>{term}</span>
                  <span style={{ color: '#666' }}>{count}</span>
                </div>
              ))}
            </div>
          </div>
        </FullWidthCard>
      )}
    </AnalyticsContainer>
  );
}

export default Analytics;