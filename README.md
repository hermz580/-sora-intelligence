# Sora Market Intelligence System - Executive Summary

## 1. Project Overview

The **Sora Market Intelligence System** is a sophisticated, automated ecosystem designed to monitor, analyze, and engage with the Sora creator community. By scraping public data from `sora.com/explore`, the system provides deep insights into video generation trends, creator performance, and viral content patterns. Beyond simple analysis, it facilitates a proactive YouTube content strategy through automated outreach and a specialized curation workflow.

## 2. Design Philosophy & Rationale

* **Intelligence-Driven Action**: The platform is not just a data harvester; it is designed to connect the dots between raw video metrics and actionable creator collaboration.
* **Responsible Scraping**: Implements exponential backoff, rotating headers, and strict adherence to public metadata to ensure compliance and ethical data collection.
* **Creator-First Cooperation**: The "OK Override" system allows for rapid pre-curation while maintaining a rigorous audit trail and instant removal capabilities if creators object.
* **Scalable Architecture**: A modular Python/Flask backend and React frontend ensure the system can handle increasing volumes of video data as the Sora platform grows.

## 3. System Architecture & Data Flow

The system follows a pipeline architecture:

1. **Ingestion**: `SoraScraper` (Selenium) extracts metadata from the web.
2. **Storage**: Data is persisted in a PostgreSQL DB using SQLAlchemy ORM.
3. **Processing**: `TrendAnalyzer` calculates engagement rates, viral thresholds, and theme clusters.
4. **Operationalization**: `CollaborationManager` recommends outreach targets; `VideoDownloader` handles curation.
5. **Visualization**: React-based dashboard provides a Command & Control interface for all operations.

## 4. Component Analysis

### 4.1 Core System Orchestrator

* **Filename**: `main.py`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (System Entry Point)
* **Purpose**: Acts as the central command-line interface and orchestrator. It manages the lifecycle of scraping jobs, analytics processing, and the scheduler loop.
* **Dependencies & Inputs**:
  * *Inputs*: CLI arguments (`scrape`, `scheduler`, `analytics`, `init-db`), `.env` configuration.
  * *Dependencies*: `click`, `schedule`, `scraper.sora_scraper`, `analytics.trend_analyzer`.
* **Execution & Automation**: executed via `python main.py <command>`. The `scheduler` command enters an infinite loop for 24/7 operation.
* **Outputs & Data Destination**:
  * *Outputs*: Console logs (stdout/stderr).
  * *Destination*: Triggers downstream database updates via modules.
* **Summary of Output Data**: Operational logs, error tracebacks, and process status indicators.
* **Potential Issues & Notes**: This is the single point of failure for the automation loop; if this process dies, all background monitoring ceases.

### 4.2 Database Layer

* **Filename**: `models/database.py`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (Data Backbone)
* **Purpose**: Defines the SQLAlchemy ORM schema and handles all database connectivity, session management, and migrations.
* **Dependencies & Inputs**:
  * *Inputs*: Connection string from environment variables.
  * *Dependencies*: `sqlalchemy`, `pg8000` (or `psycopg2`).
* **Execution & Automation**: Imported by all other modules requiring persistence. `init_db()` is called manually or on startup.
* **Outputs & Data Destination**:
  * *Outputs*: Python objects representing database rows.
  * *Destination*: PostgreSQL Tables (`creators`, `videos`, `trends`, `outreach_logs`).
* **Summary of Output Data**: Structured relational data representing the entire state of the intelligence system.
* **Potential Issues & Notes**: Schema changes require careful migration management (Alembic recommended for future).

### 4.3 Intelligence Gathering

* **Filename**: `scraper/sora_scraper.py`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (Primary Data Source)
* **Purpose**: Headless browser automation engine that navigates `sora.com`, handles infinite scrolling, and parses DOM elements into structured data.
* **Dependencies & Inputs**:
  * *Inputs*: Target URLs (`/explore`, `/creators`), CSS Selectors.
  * *Dependencies*: `selenium`, `webdriver_manager`, `bs4`.
* **Execution & Automation**: Triggered by `main.py` scheduler or manual override. Runs in headless Chrome.
* **Outputs & Data Destination**:
  * *Outputs*: Raw dictionaries of video/creator metadata.
  * *Destination*: Passed to `Database` for storage.
* **Summary of Output Data**: Video Prompts, View Counts, Like Counts, Creator Handles, URLs, Timestamps.
* **Potential Issues & Notes**: Highly sensitive to DOM changes on the target site. Requires constant selector validation.

### 4.4 Analytics Engine

* **Filename**: `analytics/trend_analyzer.py`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (Logic Core)
* **Purpose**: Processes raw data to compute advanced metrics like "Engagement Rate", "Viral Velocity", and "Theme Clustering".
* **Dependencies & Inputs**:
  * *Inputs*: Raw video/creator records from Database.
  * *Dependencies*: `pandas`, `numpy`, `scikit-learn` (for clustering).
* **Execution & Automation**: Runs post-scrape or on-demand via `main.py analytics`.
* **Outputs & Data Destination**:
  * *Outputs*: Aggregated stats, rankings, and trend reports.
  * *Destination*: Updates `Trend` table and `Creator` scores in DB.
* **Summary of Output Data**: Viral thresholds, top 10 lists, growth percentages, text usage frequency.
* **Potential Issues & Notes**: Computationally intensive as the dataset grows; may need optimized SQL queries instead of Python-side processing.

### 4.5 Outreach Automation

* **Filename**: `outreach/collaboration_manager.py`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (Action Module)
* **Purpose**: Identifies high-value creators based on analytics and manages the communication lifecycle (drafting, sending, status tracking).
* **Dependencies & Inputs**:
  * *Inputs*: `Creator` objects with high scores, Email/DM templates.
  * *Dependencies*: SMTP client or API (e.g., SendGrid/Gmail).
* **Execution & Automation**: Scheduled daily via `main.py`.
* **Outputs & Data Destination**:
  * *Outputs*: Sent emails/messages.
  * *Destination*: Updates `outreach_log` table.
* **Summary of Output Data**: Timestamp of contact, template ID used, response status.
* **Potential Issues & Notes**: High risk of being flagged as spam if heuristics are too aggressive. Strict "cool-down" periods enforced.

### 4.6 Asset Management

* **Filename**: `downloader/video_downloader.py`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (Curation Tool)
* **Purpose**: Manages the physical downloading of video assets for approved creators ("OK Override" workflow). Ensures audit trails for permissions.
* **Dependencies & Inputs**:
  * *Inputs*: Video URLs, Authorization tokens.
  * *Dependencies*: `requests`, `ffmpeg` (for transcoding if needed).
* **Execution & Automation**: Triggered when a creator is marked `approved` or manually via dashboard.
* **Outputs & Data Destination**:
  * *Outputs*: `.mp4` video files on local disk.
  * *Destination*: `assets/curated/` directory.
* **Summary of Output Data**: File system paths, file sizes, checksums.
* **Potential Issues & Notes**: Must respect copyright/DMCA take-down requests immediately.

### 4.7 API Backend

* **Filename**: `api/flask_app.py`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (Interface Layer)
* **Purpose**: serves the REST API consumed by the frontend dashboard. Exposes system control and data querying capabilities.
* **Dependencies & Inputs**:
  * *Inputs*: HTTP Requests.
  * *Dependencies*: `flask`, `flask-cors`, `sqlalchemy`.
* **Execution & Automation**: Served via WSGI server (e.g., Gunicorn) or `flask run`.
* **Outputs & Data Destination**:
  * *Outputs*: JSON responses.
  * *Destination*: React Frontend.
* **Summary of Output Data**: API payloads containing tabular data, status messages, and charts.
* **Potential Issues & Notes**: Needs strict CORS and authentication (JWT) for production safety.

### 4.8 Frontend Dashboard

* **Filename**: `frontend/src/App.jsx`
* **Last Modified**: 2026-01-04
* **Status**: **Active** (User Interface)
* **Purpose**: The main visual entry point. Renders the control panel, charts, and management tables.
* **Dependencies & Inputs**:
  * *Inputs*: JSON data from `flask_app.py`.
  * *Dependencies*: `react`, `chart.js`, `axios`.
* **Execution & Automation**: compiled inputs via Vite/Webpack. Runs in user browser.
* **Outputs & Data Destination**:
  * *Outputs*: DOM updates.
  * *Destination*: User screen.
* **Summary of Output Data**: Visual representations of analytics and control buttons.
* **Potential Issues & Notes**: Ensure responsive design for mobile monitoring.

## 5. Data Schema Guide

* **Creators**: Tracks handles, profile URLs, total engagement, and ranking scores.
* **Videos**: Captures IDs, prompts, aspect ratios, view/like counts, and engagement rates.
* **Trends**: Maps theme values to occurrences and total engagement depth.
* **Outreach Log**: Records sent messages, templates used, and creator responses (accepted/declined).
* **Analytics Snapshots**: Historical snapshots of growth metrics for long-term trend analysis.

## 6. Project Setup & Installation

1. **Clone & Navigate**: `git clone <repo_url> && cd -sora-intelligence`
2. **Environment**: `cp .env.example .env` (Configure `DATABASE_URL` and `FLASK_SECRET_KEY`).
3. **Docker (Streamlined)**: `docker-compose up -d`
4. **Local Python**:
    * `python -m venv venv`
    * `pip install -r requirements.txt`
    * `python main.py init-db`

## 7. How to Run the Platform

* **Start Backend**: `python main.py scheduler` (Starts automated scraping and analysis).
* **Start Analytics**: `python main.py analytics --full-report`
* **Launch Dashboard**: `cd frontend && npm start`
* **Trigger Scraping**: `python main.py scrape --max-videos 200`

## 8. Proposed Conventions & Best Practices

* **Naming**: Use snake_case for Python variables/functions; PascalCase for React components.
* **Error Handling**: All scraping operations must use the `scrape_with_retry` method to handle transient network issues.
* **Curation**: Never move a video to the `curated/` folder without adding `curation_notes`.
* **Outreach**: Respect `contact_status`; do not re-contact creators marked as `declined` or `no_response` within 30 days.

## 9. Action Plan & Next Steps

1. **Phase 1**: Finalize PostgreSQL connection strings and run `init-db`.
2. **Phase 2**: Execute a pilot scrape of 50 videos to verify `SoraScraper` selector stability.
3. **Phase 3**: Verify `TrendAnalyzer` logic with pilot data.
4. **Phase 4**: Test the "OK Override" download workflow.
5. **Phase 5**: Full dashboard deployment and YouTube integration test.
