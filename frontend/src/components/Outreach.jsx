import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { toast } from 'react-toastify';
import { api } from '../services/api';

const OutreachContainer = styled.div`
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

const CardTitle = styled.h2`
  color: #333;
  margin-bottom: 1.5rem;
  font-size: 1.5rem;
  font-weight: 600;
`;

const FormContainer = styled.form`
  display: flex;
  flex-direction: column;
  gap: 1rem;
`;

const FormGroup = styled.div`
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
`;

const Label = styled.label`
  font-weight: 500;
  color: #333;
`;

const Select = styled.select`
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  background: white;
`;

const Input = styled.input`
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
`;

const TextArea = styled.textarea`
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  min-height: 120px;
  resize: vertical;
`;

const Button = styled.button`
  padding: 0.75rem 1.5rem;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  
  &:hover {
    background: #5a6fd8;
  }
  
  &:disabled {
    background: #ccc;
    cursor: not-allowed;
  }
`;

const RecommendationsList = styled.div`
  display: flex;
  flex-direction: column;
  gap: 1rem;
  max-height: 600px;
  overflow-y: auto;
`;

const RecommendationCard = styled.div`
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 1rem;
  background: #f9f9f9;
  transition: all 0.2s ease;
  
  &:hover {
    background: #f0f0f0;
    transform: translateY(-2px);
  }
`;

const CreatorHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
`;

const CreatorHandle = styled.h3`
  margin: 0;
  color: #333;
  font-size: 1.1rem;
`;

const RankScore = styled.span`
  background: #667eea;
  color: white;
  padding: 0.25rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
`;

const CreatorStats = styled.div`
  display: flex;
  gap: 1rem;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: #666;
`;

const StatItem = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 60px;
`;

const StatValue = styled.span`
  font-weight: 600;
  color: #333;
`;

const StatLabel = styled.span`
  font-size: 0.8rem;
  color: #666;
`;

const NicheTag = styled.span`
  background: #e3f2fd;
  color: #1976d2;
  padding: 0.25rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
  margin-right: 0.5rem;
`;

const ActionButtons = styled.div`
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
`;

const ActionButton = styled.button`
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 500;
  transition: all 0.2s ease;
  
  &.primary {
    background: #667eea;
    color: white;
    
    &:hover {
      background: #5a6fd8;
    }
  }
  
  &.secondary {
    background: #f5f5f5;
    color: #333;
    
    &:hover {
      background: #e0e0e0;
    }
  }
`;

const MessagePreview = styled.div`
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 1rem;
  margin-top: 1rem;
  font-family: monospace;
  font-size: 0.9rem;
  white-space: pre-wrap;
`;

const EffectivenessCard = styled(Card)`
  grid-column: 1 / -1;
`;

const MetricsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
`;

const MetricCard = styled.div`
  background: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 1rem;
  text-align: center;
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

const TemplateStats = styled.div`
  margin-top: 1rem;
`;

const TemplateStat = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0;
  border-bottom: 1px solid #eee;
  
  &:last-child {
    border-bottom: none;
  }
`;

const TemplateName = styled.span`
  font-weight: 500;
  color: #333;
`;

const TemplateStatsValue = styled.span`
  color: #666;
  font-size: 0.9rem;
`;

function Outreach() {
  const [recommendations, setRecommendations] = useState([]);
  const [effectiveness, setEffectiveness] = useState(null);
  const [selectedCreator, setSelectedCreator] = useState(null);
  const [messagePreview, setMessagePreview] = useState('');
  const [formData, setFormData] = useState({
    template_type: 'mid_tier',
    sender_name: 'Harp',
    custom_message: ''
  });
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);

  useEffect(() => {
    fetchRecommendations();
    fetchEffectiveness();
  }, []);

  const fetchRecommendations = async () => {
    try {
      const response = await api.get('/outreach/recommendations?limit=20');
      setRecommendations(response.data.recommendations);
    } catch (error) {
      console.error('Error fetching recommendations:', error);
      toast.error('Failed to load outreach recommendations');
    }
  };

  const fetchEffectiveness = async () => {
    try {
      const response = await api.get('/outreach/effectiveness');
      setEffectiveness(response.data);
    } catch (error) {
      console.error('Error fetching effectiveness:', error);
      toast.error('Failed to load effectiveness data');
    } finally {
      setLoading(false);
    }
  };

  const generateMessagePreview = async (creatorId) => {
    try {
      const creator = recommendations.find(r => r.creator_id === creatorId);
      if (!creator) return;

      // This would ideally be an API endpoint, but for now we'll simulate it
      const mockMessage = {
        subject: `Collaboration Opportunity - Your Amazing ${creator.niche} Content`,
        body: `Hi @${creator.handle},\n\nI've been following your work on Sora - your content is incredible! The ${creator.niche} videos you create really stand out in the community.\n\nI'm building a collaborative creator community focused on showcasing the best of what Sora creators are making. We're creating compilation content for YouTube that highlights exceptional work from creators like you, with full attribution and links back to your original content.\n\nWould you be interested in being featured in our upcoming "Best ${creator.niche} Content" compilation? We'd include your work prominently and connect you with other top creators in this space.\n\nThis is completely free - we just want to celebrate great Sora content and help creators get more visibility.\n\nLet me know if you're interested!\n\nBest regards,\n${formData.sender_name}`
      };

      setMessagePreview(`Subject: ${mockMessage.subject}\n\n${mockMessage.body}`);
    } catch (error) {
      console.error('Error generating message preview:', error);
    }
  };

  const handleSendOutreach = async (creatorId) => {
    try {
      setSending(true);
      const response = await api.post('/outreach/send', {
        creator_id: creatorId,
        template_type: formData.template_type,
        sender_name: formData.sender_name
      });

      if (response.data.success) {
        toast.success('Outreach message sent successfully!');
        // Refresh recommendations
        fetchRecommendations();
        setSelectedCreator(null);
        setMessagePreview('');
      }
    } catch (error) {
      console.error('Error sending outreach:', error);
      toast.error('Failed to send outreach message');
    } finally {
      setSending(false);
    }
  };

  const handleBatchOutreach = async () => {
    try {
      setSending(true);
      const creatorIds = recommendations.slice(0, 5).map(r => r.creator_id);
      
      const response = await api.post('/outreach/batch', {
        creator_ids: creatorIds,
        template_type: formData.template_type,
        sender_name: formData.sender_name
      });

      toast.success(`Batch outreach sent to ${response.data.successful} creators!`);
      fetchRecommendations();
    } catch (error) {
      console.error('Error sending batch outreach:', error);
      toast.error('Failed to send batch outreach');
    } finally {
      setSending(false);
    }
  };

  const handleFormChange = (key, value) => {
    setFormData(prev => ({ ...prev, [key]: value }));
  };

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
        Loading outreach data...
      </div>
    );
  }

  return (
    <OutreachContainer>
      <Card>
        <CardTitle>Send Outreach</CardTitle>
        <FormContainer>
          <FormGroup>
            <Label>Message Template</Label>
            <Select
              value={formData.template_type}
              onChange={(e) => handleFormChange('template_type', e.target.value)}
            >
              <option value="top_tier">Top Tier - High Engagement Creators</option>
              <option value="mid_tier">Mid Tier - Established Creators</option>
              <option value="rising_star">Rising Star - Emerging Creators</option>
              <option value="follow_up">Follow Up - Previous Contacts</option>
            </Select>
          </FormGroup>

          <FormGroup>
            <Label>Your Name</Label>
            <Input
              type="text"
              value={formData.sender_name}
              onChange={(e) => handleFormChange('sender_name', e.target.value)}
              placeholder="Enter your name"
            />
          </FormGroup>

          <FormGroup>
            <Label>Custom Message (Optional)</Label>
            <TextArea
              value={formData.custom_message}
              onChange={(e) => handleFormChange('custom_message', e.target.value)}
              placeholder="Add any custom message or notes..."
            />
          </FormGroup>

          <Button 
            onClick={handleBatchOutreach}
            disabled={sending || recommendations.length === 0}
          >
            {sending ? 'Sending...' : 'Send Batch Outreach (Top 5)'}
          </Button>
        </FormContainer>
      </Card>

      <Card>
        <CardTitle>Recommended Creators</CardTitle>
        <RecommendationsList>
          {recommendations.map((creator) => (
            <RecommendationCard key={creator.creator_id}>
              <CreatorHeader>
                <CreatorHandle>@{creator.handle}</CreatorHandle>
                <RankScore>{creator.rank_score?.toFixed(1)}</RankScore>
              </CreatorHeader>
              
              <CreatorStats>
                <StatItem>
                  <StatValue>{creator.total_videos}</StatValue>
                  <StatLabel>Videos</StatLabel>
                </StatItem>
                <StatItem>
                  <StatValue>{(creator.avg_engagement_rate * 100)?.toFixed(1)}%</StatValue>
                  <StatLabel>Engagement</StatLabel>
                </StatItem>
                <StatItem>
                  <StatValue>{creator.top_video_title ? 'Yes' : 'No'}</StatValue>
                  <StatLabel>Top Content</StatLabel>
                </StatItem>
              </CreatorStats>

              <div style={{ marginBottom: '0.5rem' }}>
                <NicheTag>{creator.niche}</NicheTag>
                <span style={{ fontSize: '0.9rem', color: '#666' }}>
                  Template: {creator.recommended_template}
                </span>
              </div>

              <ActionButtons>
                <ActionButton
                  className="primary"
                  onClick={() => {
                    setSelectedCreator(creator.creator_id);
                    generateMessagePreview(creator.creator_id);
                  }}
                >
                  Preview Message
                </ActionButton>
                <ActionButton
                  className="secondary"
                  onClick={() => handleSendOutreach(creator.creator_id)}
                  disabled={sending}
                >
                  {sending ? 'Sending...' : 'Send Now'}
                </ActionButton>
              </ActionButtons>

              {selectedCreator === creator.creator_id && messagePreview && (
                <MessagePreview>
                  {messagePreview}
                </MessagePreview>
              )}
            </RecommendationCard>
          ))}
        </RecommendationsList>
      </Card>

      {effectiveness && (
        <EffectivenessCard>
          <CardTitle>Campaign Effectiveness</CardTitle>
          
          <MetricsGrid>
            <MetricCard>
              <MetricValue>{effectiveness.total_outreach_sent || 0}</MetricValue>
              <MetricLabel>Total Sent</MetricLabel>
            </MetricCard>
            <MetricCard>
              <MetricValue>{effectiveness.total_responses || 0}</MetricValue>
              <MetricLabel>Total Responses</MetricLabel>
            </MetricCard>
            <MetricCard>
              <MetricValue>{((effectiveness.overall_response_rate || 0) * 100).toFixed(1)}%</MetricValue>
              <MetricLabel>Response Rate</MetricLabel>
            </MetricCard>
            <MetricCard>
              <MetricValue>{effectiveness.avg_response_time_hours?.toFixed(1) || '0.0'}</MetricValue>
              <MetricLabel>Avg Response (hrs)</MetricLabel>
            </MetricCard>
          </MetricsGrid>

          <TemplateStats>
            <h4 style={{ marginBottom: '1rem', color: '#333' }}>Performance by Template</h4>
            {effectiveness.template_effectiveness && Object.entries(effectiveness.template_effectiveness).map(([template, stats]) => (
              <TemplateStat key={template}>
                <TemplateName>{template.replace('_', ' ').toUpperCase()}</TemplateName>
                <TemplateStatsValue>
                  {stats.sent} sent • {stats.responses} responses • {((stats.response_rate || 0) * 100).toFixed(1)}% rate
                </TemplateStatsValue>
              </TemplateStat>
            ))}
          </TemplateStats>
        </EffectivenessCard>
      )}
    </OutreachContainer>
  );
}

export default Outreach;