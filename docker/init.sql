-- Initialize database for Sora Intelligence System
-- This script runs when the PostgreSQL container starts for the first time
-- Create extensions if they don't exist
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
-- We let SQLAlchemy handle table and index creation in Python code
-- to ensure consistency between the code and the database schema.