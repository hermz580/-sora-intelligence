# Sora Market Intelligence System

A comprehensive automated market intelligence system that monitors Sora's public Explore feed, analyzes trending content, identifies top creators, and enables systematic outreach for building a collaborative creator community and YouTube content strategy.

## 🚀 Features

- **Automated Web Scraping**: Extracts public metadata from sora.com/explore using Selenium
- **Data Storage**: Persistent PostgreSQL database for trend analysis
- **Analytics Engine**: Processes engagement metrics and identifies patterns
- **Creator Ranking System**: Scores and categorizes top performers
- **Outreach Automation**: Generates personalized collaboration requests
- **Dashboard Interface**: Visualizes trends and manages creator relationships
- **YouTube Integration**: Tracks which content strategies perform best

## 🛠 Technology Stack

- **Backend**: Python 3.11+, Flask, SQLAlchemy
- **Frontend**: React, Chart.js, Styled Components
- **Database**: PostgreSQL
- **Scraping**: Selenium WebDriver, BeautifulSoup4
- **Task Scheduling**: APScheduler
- **Containerization**: Docker, Docker Compose

## 📋 Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 18+ (for frontend development)
- PostgreSQL (if running without Docker)

## 🚀 Quick Start

### Using Docker (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd sora-intelligence
```

2. Copy environment configuration:
```bash
cp .env.example .env
```

3. Edit `.env` file with your configuration

4. Start the system:
```bash
docker-compose up -d
```

5. Access the dashboard:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000
- API Documentation: http://localhost:5000/api/health

### Local Development

1. Set up Python environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Set up PostgreSQL database:
```bash
createdb sora_intel
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

4. Initialize database:
```bash
python models/database.py
```

5. Start backend:
```bash
python api/flask_app.py
```

6. Start frontend (in separate terminal):
```bash
cd frontend
npm install
npm start
```

## 📊 System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Scraper   │───▶│   Database      │───▶│   Analytics     │
│   (Selenium)    │    │   (PostgreSQL)  │    │   Engine        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                        ┌─────────────────┐    ┌─────────────────┐
                        │   Flask API     │    │   Outreach      │
                        │   Backend       │    │   Manager       │
                        └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                        ┌─────────────────┐    ┌─────────────────┐
                        │   React         │    │   YouTube       │
                        │   Frontend      │    │   Integration   │
                        └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
sora-intelligence/
├── api/                    # Flask REST API
│   ├── flask_app.py       # Main Flask application
│   └── routes/            # API route modules
├── analytics/             # Analytics engine
│   └── trend_analyzer.py  # Trend analysis logic
├── scraper/               # Web scraping
│   └── sora_scraper.py    # Sora scraping implementation
├── outreach/              # Outreach automation
│   └── collaboration_manager.py
├── models/                # Database models
│   └── database.py        # SQLAlchemy models
├── scheduler/             # Task scheduling
│   └── tasks.py           # APScheduler tasks
├── frontend/              # React dashboard
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── services/      # API services
│   │   └── App.jsx        # Main React app
│   └── package.json
├── docker/                # Docker configuration
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── Dockerfile.scheduler
│   └── init.sql
├── docker-compose.yml     # Docker Compose configuration
├── requirements.txt       # Python dependencies
├── .env.example          # Environment configuration template
└── README.md
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/sora_intel

# Flask
FLASK_SECRET_KEY=your-secret-key-here
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# Scraping
MAX_VIDEOS_PER_SCRAPE=500
SCRAPE_INTERVAL_HOURS=6
```

### Database Schema

The system uses PostgreSQL with the following main tables:

- **videos**: Stores video metadata and engagement metrics
- **creators**: Creator profiles and ranking information
- **trends**: Identified trends and patterns
- **outreach_log**: Outreach message tracking
- **style_tags**: Video categorization tags

## 📊 API Endpoints

### Videos
- `GET /api/videos` - List videos with pagination and filtering
- `GET /api/videos/:id` - Get specific video details

### Creators
- `GET /api/creators` - List creators with pagination and filtering
- `GET /api/creators/:id` - Get specific creator details
- `PUT /api/creators/:id` - Update creator information
- `GET /api/creators/ranked` - Get ranked creators

### Analytics
- `GET /api/analytics/summary` - Get analytics summary
- `GET /api/analytics/viral` - Get viral content analysis
- `GET /api/analytics/trends` - Get trend analysis

### Outreach
- `GET /api/outreach/recommendations` - Get outreach recommendations
- `POST /api/outreach/send` - Send outreach message
- `POST /api/outreach/batch` - Send batch outreach
- `GET /api/outreach/effectiveness` - Get effectiveness metrics

### Dashboard
- `GET /api/dashboard/summary` - Get dashboard summary data

## 🔍 Scraping Configuration

The scraper can be configured via environment variables:

- `MAX_VIDEOS_PER_SCRAPE`: Maximum videos to scrape per run (default: 500)
- `SCRAPE_INTERVAL_HOURS`: Hours between scrapes (default: 6)
- `SELENIUM_TIMEOUT`: WebDriver timeout in seconds (default: 15)

## 📈 Analytics Features

### Engagement Metrics
- Total views, likes, comments, shares
- Average engagement rates
- Viral content identification (top 10%)

### Trend Analysis
- Trending themes from titles/descriptions
- Prompt pattern analysis
- Aspect ratio performance comparison
- Creator ranking algorithm

### Outreach Effectiveness
- Response rate tracking
- Template performance comparison
- Follow-up scheduling

## 🎯 Creator Ranking Algorithm

Creators are ranked based on:
- **Total Engagement** (40%): Sum of likes, comments, shares
- **Average Engagement Rate** (30%): Consistency of performance
- **Output Consistency** (20%): Standard deviation of engagement
- **Growth Trajectory** (10%): Recent vs historical performance

## 📧 Outreach Templates

The system includes three outreach templates:

1. **Top Tier**: For high-engagement creators with personalized messaging
2. **Mid Tier**: For established creators with professional tone
3. **Rising Star**: For emerging creators with encouraging tone

## 🛡️ Compliance & Ethics

✅ **Allowed**:
- Scraping publicly visible metadata only
- Analyzing public engagement data
- Contacting creators via public channels
- Using approved content with attribution

❌ **Not Allowed**:
- Downloading videos without permission
- Scraping private/authenticated content
- Using content without creator approval
- Violating rate limits or terms of service

## 🚨 Rate Limiting

The system implements responsible scraping:
- Maximum 1 request per 5 seconds
- Exponential backoff on failures
- Rotating User-Agent headers
- Respecting robots.txt

## 🔧 Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
flake8
```

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migration
alembic upgrade head
```

## 🚀 Production Deployment

1. Set up production database
2. Configure environment variables
3. Build Docker images:
```bash
docker-compose -f docker-compose.prod.yml build
```

4. Run database migrations
5. Start services:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 📈 Monitoring

- Application logs: `docker-compose logs -f`
- Database health: Check PostgreSQL connection
- API health: `GET /api/health`
- Scraping status: Check scheduler logs

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check PostgreSQL is running
   - Verify DATABASE_URL in .env
   - Check network connectivity

2. **Scraper Not Working**
   - Check Selenium WebDriver
   - Verify internet connection
   - Check rate limiting

3. **Frontend Not Loading**
   - Check backend API is accessible
   - Verify REACT_APP_API_URL
   - Check CORS configuration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation

---

**Note**: This system is designed for educational and research purposes. Always respect platform terms of service and creator rights when using this tool.