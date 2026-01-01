import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { toast } from 'react-toastify';
import { api } from '../services/api';

const VideosContainer = styled.div`
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
`;

const PageTitle = styled.h1`
  color: #333;
  margin-bottom: 2rem;
  font-size: 2rem;
  font-weight: 600;
`;

const FiltersContainer = styled.div`
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  align-items: center;
`;

const FilterSelect = styled.select`
  padding: 0.5rem 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  background: white;
  font-size: 1rem;
  min-width: 150px;
`;

const SearchInput = styled.input`
  padding: 0.5rem 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  min-width: 200px;
`;

const VideosGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
  margin-top: 1rem;
`;

const VideoCard = styled.div`
  background: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 1.5rem;
  transition: all 0.2s ease;
  
  &:hover {
    background: #f0f0f0;
    transform: translateY(-2px);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  }
`;

const VideoHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
`;

const VideoTitle = styled.h3`
  margin: 0;
  color: #333;
  font-size: 1.1rem;
  font-weight: 600;
  flex: 1;
  margin-right: 1rem;
`;

const EngagementBadge = styled.span`
  background: ${props => {
    const rate = props.rate || 0;
    if (rate > 0.2) return '#4caf50';
    if (rate > 0.1) return '#ff9800';
    return '#f44336';
  }};
  color: white;
  padding: 0.25rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
`;

const CreatorInfo = styled.div`
  margin-bottom: 1rem;
`;

const CreatorHandle = styled.a`
  color: #667eea;
  text-decoration: none;
  font-weight: 500;
  
  &:hover {
    text-decoration: underline;
  }
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.5rem;
  margin-bottom: 1rem;
`;

const StatItem = styled.div`
  text-align: center;
  padding: 0.5rem;
  background: white;
  border-radius: 6px;
`;

const StatValue = styled.div`
  font-weight: 600;
  color: #333;
  font-size: 1rem;
`;

const StatLabel = styled.div`
  font-size: 0.8rem;
  color: #666;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const VideoMeta = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: #666;
`;

const Duration = styled.span``;

const AspectRatio = styled.span``;

const Resolution = styled.span``;

const PromptSection = styled.div`
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
`;

const PromptLabel = styled.div`
  font-weight: 500;
  color: #333;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
`;

const PromptText = styled.div`
  background: white;
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: 0.75rem;
  font-size: 0.9rem;
  color: #333;
  font-style: italic;
  max-height: 100px;
  overflow-y: auto;
`;

const VideoUrl = styled.a`
  display: inline-block;
  margin-top: 0.5rem;
  color: #667eea;
  text-decoration: none;
  font-size: 0.9rem;
  
  &:hover {
    text-decoration: underline;
  }
`;

const Pagination = styled.div`
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
`;

const PageButton = styled.button`
  padding: 0.5rem 1rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  background: white;
  cursor: pointer;
  font-size: 0.9rem;
  
  &:hover:not(:disabled) {
    background: #f5f5f5;
  }
  
  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
  
  &.active {
    background: #667eea;
    color: white;
    border-color: #667eea;
  }
`;

const LoadingSpinner = styled.div`
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
  color: #666;
`;

const NoData = styled.div`
  text-align: center;
  padding: 3rem;
  color: #666;
`;

function Videos() {
  const [videos, setVideos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    creator_id: '',
    min_engagement: '',
    search: ''
  });
  const [pagination, setPagination] = useState({
    page: 1,
    per_page: 20,
    total: 0,
    pages: 0
  });
  const [sortBy, setSortBy] = useState('scraped_at');
  const [sortOrder, setSortOrder] = useState('desc');

  useEffect(() => {
    fetchVideos();
  }, [filters, pagination.page, sortBy, sortOrder]);

  const fetchVideos = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams({
        page: pagination.page,
        per_page: pagination.per_page,
        sort_by: sortBy,
        sort_order: sortOrder,
        ...filters
      });

      const response = await api.get(`/videos?${params}`);
      setVideos(response.data.videos);
      setPagination(prev => ({
        ...prev,
        total: response.data.pagination.total,
        pages: response.data.pagination.pages
      }));
    } catch (error) {
      console.error('Error fetching videos:', error);
      toast.error('Failed to load videos');
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
    setPagination(prev => ({ ...prev, page: 1 }));
  };

  const handleSort = (column) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'desc' ? 'asc' : 'desc');
    } else {
      setSortBy(column);
      setSortOrder('desc');
    }
  };

  const formatDuration = (seconds) => {
    if (!seconds) return 'N/A';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const formatEngagementRate = (rate) => {
    if (!rate) return '0.0%';
    return (rate * 100).toFixed(1) + '%';
  };

  const renderPagination = () => {
    const pages = [];
    const maxVisiblePages = 5;
    const startPage = Math.max(1, pagination.page - Math.floor(maxVisiblePages / 2));
    const endPage = Math.min(pagination.pages, startPage + maxVisiblePages - 1);

    for (let i = startPage; i <= endPage; i++) {
      pages.push(
        <PageButton
          key={i}
          className={i === pagination.page ? 'active' : ''}
          onClick={() => setPagination(prev => ({ ...prev, page: i }))}
        >
          {i}
        </PageButton>
      );
    }

    return (
      <Pagination>
        <PageButton
          onClick={() => setPagination(prev => ({ ...prev, page: prev.page - 1 }))}
          disabled={pagination.page === 1}
        >
          Previous
        </PageButton>
        {pages}
        <PageButton
          onClick={() => setPagination(prev => ({ ...prev, page: prev.page + 1 }))}
          disabled={pagination.page === pagination.pages}
        >
          Next
        </PageButton>
      </Pagination>
    );
  };

  return (
    <VideosContainer>
      <PageTitle>Video Library</PageTitle>
      
      <FiltersContainer>
        <SearchInput
          placeholder="Search videos..."
          value={filters.search}
          onChange={(e) => handleFilterChange('search', e.target.value)}
        />
        
        <FilterSelect
          value={filters.min_engagement}
          onChange={(e) => handleFilterChange('min_engagement', e.target.value)}
        >
          <option value="">All Engagement</option>
          <option value="0.05">5%+ Engagement</option>
          <option value="0.1">10%+ Engagement</option>
          <option value="0.2">20%+ Engagement</option>
        </FilterSelect>
        
        <FilterSelect
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
        >
          <option value="scraped_at">Date Scraped</option>
          <option value="engagement_rate">Engagement Rate</option>
          <option value="view_count">View Count</option>
          <option value="like_count">Like Count</option>
        </FilterSelect>
      </FiltersContainer>

      {loading ? (
        <LoadingSpinner>Loading videos...</LoadingSpinner>
      ) : videos.length === 0 ? (
        <NoData>No videos found. Try adjusting your filters or run the scraper to collect data.</NoData>
      ) : (
        <>
          <VideosGrid>
            {videos.map((video) => (
              <VideoCard key={video.id}>
                <VideoHeader>
                  <VideoTitle>
                    {video.title || 'Untitled Video'}
                  </VideoTitle>
                  <EngagementBadge rate={video.engagement_rate}>
                    {formatEngagementRate(video.engagement_rate)}
                  </EngagementBadge>
                </VideoHeader>

                <CreatorInfo>
                  <CreatorHandle 
                    href={video.creator_profile_url || '#'} 
                    target="_blank" 
                    rel="noopener noreferrer"
                  >
                    @{video.creator_handle || 'Unknown'}
                  </CreatorHandle>
                </CreatorInfo>

                <StatsGrid>
                  <StatItem>
                    <StatValue>{video.view_count?.toLocaleString() || '0'}</StatValue>
                    <StatLabel>Views</StatLabel>
                  </StatItem>
                  <StatItem>
                    <StatValue>{video.like_count?.toLocaleString() || '0'}</StatValue>
                    <StatLabel>Likes</StatLabel>
                  </StatItem>
                  <StatItem>
                    <StatValue>{video.comment_count?.toLocaleString() || '0'}</StatValue>
                    <StatLabel>Comments</StatLabel>
                  </StatItem>
                  <StatItem>
                    <StatValue>{video.share_count?.toLocaleString() || '0'}</StatValue>
                    <StatLabel>Shares</StatLabel>
                  </StatItem>
                </StatsGrid>

                <VideoMeta>
                  <Duration>{formatDuration(video.duration_seconds)}</Duration>
                  <AspectRatio>{video.aspect_ratio || 'N/A'}</AspectRatio>
                  <Resolution>{video.resolution || 'N/A'}</Resolution>
                </VideoMeta>

                {video.prompt && (
                  <PromptSection>
                    <PromptLabel>Prompt</PromptLabel>
                    <PromptText>
                      {video.prompt.length > 200 ? `${video.prompt.substring(0, 200)}...` : video.prompt}
                    </PromptText>
                  </PromptSection>
                )}

                {video.url && (
                  <VideoUrl href={video.url} target="_blank" rel="noopener noreferrer">
                    View Original Video
                  </VideoUrl>
                )}
              </VideoCard>
            ))}
          </VideosGrid>
          
          {renderPagination()}
        </>
      )}
    </VideosContainer>
  );
}

export default Videos;