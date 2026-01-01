import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { toast } from 'react-toastify';
import { api } from '../services/api';

const CreatorsContainer = styled.div`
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

const CreatorsTable = styled.table`
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
`;

const TableHeader = styled.th`
  background: #f5f5f5;
  padding: 1rem;
  text-align: left;
  font-weight: 600;
  color: #333;
  border-bottom: 2px solid #ddd;
  cursor: pointer;
  
  &:hover {
    background: #e9e9e9;
  }
`;

const TableRow = styled.tr`
  &:nth-child(even) {
    background: #f9f9f9;
  }
  
  &:hover {
    background: #f0f0f0;
  }
`;

const TableCell = styled.td`
  padding: 1rem;
  border-bottom: 1px solid #eee;
  vertical-align: middle;
`;

const CreatorHandle = styled.div`
  font-weight: 600;
  color: #333;
  margin-bottom: 0.25rem;
`;

const CreatorUrl = styled.a`
  color: #667eea;
  text-decoration: none;
  font-size: 0.9rem;
  
  &:hover {
    text-decoration: underline;
  }
`;

const StatsContainer = styled.div`
  display: flex;
  gap: 1rem;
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

const StatusBadge = styled.span`
  padding: 0.25rem 0.75rem;
  border-radius: 16px;
  font-size: 0.8rem;
  font-weight: 500;
  text-transform: capitalize;
  background: ${props => {
    switch (props.status) {
      case 'accepted': return '#4caf50';
      case 'pending': return '#ff9800';
      case 'declined': return '#f44336';
      case 'contacted': return '#2196f3';
      default: return '#9e9e9e';
    }
  }};
  color: white;
`;

const ActionButtons = styled.div`
  display: flex;
  gap: 0.5rem;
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

function Creators() {
  const [creators, setCreators] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    contact_status: '',
    min_rank_score: '',
    search: ''
  });
  const [pagination, setPagination] = useState({
    page: 1,
    per_page: 50,
    total: 0,
    pages: 0
  });
  const [sortBy, setSortBy] = useState('rank_score');
  const [sortOrder, setSortOrder] = useState('desc');

  useEffect(() => {
    fetchCreators();
  }, [filters, pagination.page, sortBy, sortOrder]);

  const fetchCreators = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams({
        page: pagination.page,
        per_page: pagination.per_page,
        sort_by: sortBy,
        sort_order: sortOrder,
        ...filters
      });

      const response = await api.get(`/creators?${params}`);
      setCreators(response.data.creators);
      setPagination(prev => ({
        ...prev,
        total: response.data.pagination.total,
        pages: response.data.pagination.pages
      }));
    } catch (error) {
      console.error('Error fetching creators:', error);
      toast.error('Failed to load creators');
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

  const handleSendOutreach = async (creatorId) => {
    try {
      const response = await api.post('/outreach/send', {
        creator_id: creatorId,
        template_type: 'mid_tier',
        sender_name: 'Harp'
      });

      if (response.data.success) {
        toast.success('Outreach message sent!');
        fetchCreators(); // Refresh the list
      }
    } catch (error) {
      console.error('Error sending outreach:', error);
      toast.error('Failed to send outreach message');
    }
  };

  const handleViewProfile = (creatorId) => {
    // In a real app, this would navigate to a detailed view
    window.open(`/creators/${creatorId}`, '_blank');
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
    <CreatorsContainer>
      <PageTitle>Creator Management</PageTitle>
      
      <FiltersContainer>
        <FilterSelect
          value={filters.contact_status}
          onChange={(e) => handleFilterChange('contact_status', e.target.value)}
        >
          <option value="">All Status</option>
          <option value="not_contacted">Not Contacted</option>
          <option value="contacted">Contacted</option>
          <option value="pending">Pending Response</option>
          <option value="accepted">Accepted</option>
          <option value="declined">Declined</option>
        </FilterSelect>
        
        <SearchInput
          placeholder="Search creators..."
          value={filters.search}
          onChange={(e) => handleFilterChange('search', e.target.value)}
        />
        
        <FilterSelect
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
        >
          <option value="rank_score">Rank Score</option>
          <option value="total_videos">Total Videos</option>
          <option value="total_engagement">Total Engagement</option>
          <option value="avg_engagement_rate">Avg Engagement</option>
        </FilterSelect>
      </FiltersContainer>

      {loading ? (
        <LoadingSpinner>Loading creators...</LoadingSpinner>
      ) : creators.length === 0 ? (
        <NoData>No creators found. Try adjusting your filters.</NoData>
      ) : (
        <>
          <CreatorsTable>
            <thead>
              <tr>
                <TableHeader onClick={() => handleSort('handle')}>
                  Creator {sortBy === 'handle' && (sortOrder === 'desc' ? '↓' : '↑')}
                </TableHeader>
                <TableHeader onClick={() => handleSort('total_videos')}>
                  Videos {sortBy === 'total_videos' && (sortOrder === 'desc' ? '↓' : '↑')}
                </TableHeader>
                <TableHeader onClick={() => handleSort('rank_score')}>
                  Rank Score {sortBy === 'rank_score' && (sortOrder === 'desc' ? '↓' : '↑')}
                </TableHeader>
                <TableHeader>Stats</TableHeader>
                <TableHeader>Status</TableHeader>
                <TableHeader>Actions</TableHeader>
              </tr>
            </thead>
            <tbody>
              {creators.map((creator) => (
                <TableRow key={creator.id}>
                  <TableCell>
                    <CreatorHandle>@{creator.handle}</CreatorHandle>
                    {creator.profile_url && (
                      <CreatorUrl href={creator.profile_url} target="_blank" rel="noopener noreferrer">
                        View Profile
                      </CreatorUrl>
                    )}
                  </TableCell>
                  <TableCell>
                    <StatValue>{creator.total_videos}</StatValue>
                  </TableCell>
                  <TableCell>
                    <StatValue>{creator.rank_score?.toFixed(1) || '0.0'}</StatValue>
                  </TableCell>
                  <TableCell>
                    <StatsContainer>
                      <StatItem>
                        <StatValue>{(creator.avg_engagement_rate * 100)?.toFixed(1) || '0.0'}%</StatValue>
                        <StatLabel>Engagement</StatLabel>
                      </StatItem>
                      <StatItem>
                        <StatValue>{creator.total_views?.toLocaleString() || '0'}</StatValue>
                        <StatLabel>Views</StatLabel>
                      </StatItem>
                    </StatsContainer>
                  </TableCell>
                  <TableCell>
                    <StatusBadge status={creator.contact_status}>
                      {creator.contact_status || 'not contacted'}
                    </StatusBadge>
                  </TableCell>
                  <TableCell>
                    <ActionButtons>
                      <ActionButton
                        className="primary"
                        onClick={() => handleSendOutreach(creator.id)}
                        disabled={creator.contact_status === 'contacted' || creator.contact_status === 'pending'}
                      >
                        {creator.contact_status === 'not_contacted' ? 'Send Outreach' : 'Follow Up'}
                      </ActionButton>
                      <ActionButton
                        className="secondary"
                        onClick={() => handleViewProfile(creator.id)}
                      >
                        View
                      </ActionButton>
                    </ActionButtons>
                  </TableCell>
                </TableRow>
              ))}
            </tbody>
          </CreatorsTable>
          
          {renderPagination()}
        </>
      )}
    </CreatorsContainer>
  );
}

export default Creators;