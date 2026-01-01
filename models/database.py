from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime
import os

Base = declarative_base()

class Creator(Base):
    __tablename__ = 'creators'
    
    id = Column(Integer, primary_key=True)
    handle = Column(String(255), unique=True, nullable=False)
    profile_url = Column(Text)
    total_videos = Column(Integer, default=0)
    total_views = Column(Integer, default=0)
    total_engagement = Column(Integer, default=0)
    avg_engagement_rate = Column(Float)
    rank_score = Column(Float)
    contact_status = Column(String(50), default='not_contacted')
    email = Column(String(255))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    videos = relationship("Video", back_populates="creator")
    outreach_logs = relationship("OutreachLog", back_populates="creator")

class Video(Base):
    __tablename__ = 'videos'
    
    id = Column(Integer, primary_key=True)
    video_id = Column(String(255), unique=True, nullable=False)
    url = Column(Text, nullable=False)
    title = Column(Text)
    description = Column(Text)
    prompt = Column(Text)
    creator_id = Column(Integer, ForeignKey('creators.id'))
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    duration_seconds = Column(Float)
    aspect_ratio = Column(String(20))
    resolution = Column(String(20))
    thumbnail_url = Column(Text)
    upload_timestamp = Column(DateTime(timezone=True))
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    engagement_rate = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    creator = relationship("Creator", back_populates="videos")
    style_tags = relationship("StyleTag", back_populates="video")

class StyleTag(Base):
    __tablename__ = 'style_tags'
    
    id = Column(Integer, primary_key=True)
    video_id = Column(Integer, ForeignKey('videos.id'))
    tag = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    video = relationship("Video", back_populates="style_tags")

class Trend(Base):
    __tablename__ = 'trends'
    
    id = Column(Integer, primary_key=True)
    trend_type = Column(String(50))  # 'theme', 'style', 'prompt_pattern'
    trend_value = Column(String(255))
    occurrences = Column(Integer, default=0)
    total_engagement = Column(Integer, default=0)
    first_seen = Column(DateTime(timezone=True))
    last_seen = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class OutreachLog(Base):
    __tablename__ = 'outreach_log'
    
    id = Column(Integer, primary_key=True)
    creator_id = Column(Integer, ForeignKey('creators.id'))
    message_template = Column(String(50))
    message_sent = Column(Text)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
    response_status = Column(String(50))  # 'pending', 'accepted', 'declined', 'no_response'
    response_text = Column(Text)
    responded_at = Column(DateTime(timezone=True))
    
    # Relationships
    creator = relationship("Creator", back_populates="outreach_logs")

class AnalyticsSnapshot(Base):
    __tablename__ = 'analytics_snapshots'
    
    id = Column(Integer, primary_key=True)
    snapshot_date = Column(DateTime(timezone=True), server_default=func.now())
    total_videos = Column(Integer)
    total_creators = Column(Integer)
    avg_engagement_rate = Column(Float)
    top_themes = Column(JSON)
    top_styles = Column(JSON)
    growth_metrics = Column(JSON)

# Database connection
def get_database_url():
    return os.getenv('DATABASE_URL', 'postgresql://sora_user:sora_pass@localhost:5432/sora_intel')

def create_database_engine():
    database_url = get_database_url()
    engine = create_engine(database_url)
    return engine

def create_session():
    engine = create_database_engine()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()

def init_database():
    engine = create_database_engine()
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_database()