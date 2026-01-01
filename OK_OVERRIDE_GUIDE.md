# OK Override System Guide

## Overview

The OK Override system provides you with the ability to download Sora videos for pre-curation and content creation, while maintaining creator cooperation safeguards and audit trails.

## Key Features

### 🎯 **OK Override Capability**
- Download any video with explicit reasoning
- All downloads logged with audit trail
- Videos start in "pending" status for review
- Creator permission requests sent automatically

### 🛡️ **Creator Cooperation Safeguards**
- Automatic permission request system
- Instant removal if creator objects
- Flagged review system for disputes
- Transparent attribution tracking

### 📁 **Curation Workflow**
- **pending/**: Videos awaiting curation review
- **curated/**: Approved videos ready for use
- **removed/**: Videos removed due to objections
- **flagged/**: Videos under review

### 📊 **Audit & Compliance**
- Complete download history with reasons
- Creator permission tracking
- Removal reason documentation
- Override decision logging

## Usage Guide

### 1. Download Video with OK Override

```bash
# API Endpoint
POST /api/ok-override/{video_id}

# Request Body
{
  "reason": "Pre-curation for quality assessment and compilation planning"
}

# Response
{
  "success": true,
  "message": "OK Override granted for video {video_id}",
  "status": "downloaded_pending_review",
  "audit_trail": "logged"
}
```

### 2. Batch Download with Override

```bash
# API Endpoint
POST /api/curation/download/batch

# Request Body
{
  "video_ids": ["vid123", "vid456", "vid789"],
  "reason": "Batch download for theme-based compilation"
}

# Response
{
  "success": true,
  "downloaded": ["vid123", "vid456"],
  "total_requested": 3,
  "total_downloaded": 2
}
```

### 3. Curate Approved Videos

```bash
# API Endpoint
POST /api/curation/curate/{video_id}

# Request Body
{
  "notes": "High quality content, good engagement, suitable for compilation"
}

# Response
{
  "success": true,
  "message": "Video curated successfully",
  "status": "curated"
}
```

### 4. Handle Creator Objections

```bash
# API Endpoint
POST /api/curation/handle-objection/{video_id}

# Request Body
{
  "creator_handle": "creatorexample",
  "objection_reason": "I don't want my video in compilations"
}

# Response
{
  "success": true,
  "message": "Creator objection handled",
  "action": "video_removed",
  "reason": "I don't want my video in compilations"
}
```

### 5. Get Curation Status

```bash
# API Endpoint
GET /api/curation/status

# Response
{
  "success": true,
  "curation_summary": {
    "total_downloaded": 150,
    "curated": 85,
    "pending": 45,
    "removed": 15,
    "flagged": 5,
    "total_size_gb": 12.5
  },
  "ok_override_summary": {
    "total_override_downloads": 150,
    "pending_review": 45,
    "curated": 85,
    "removed_due_to_objections": 15,
    "flagged_for_review": 5,
    "total_storage_gb": 12.5
  }
}
```

## Workflow Examples

### **Scenario 1: Pre-Curation for Quality Check**

1. **Download with OK Override**
   ```bash
   POST /api/ok-override/vid123
   Reason: "Pre-curation quality assessment for potential compilation"
   ```

2. **Review and Curate**
   ```bash
   POST /api/curation/curate/vid123
   Notes: "Excellent quality, perfect for nature compilation"
   ```

3. **Request Creator Permission**
   ```bash
   POST /api/curation/request-permission/vid123
   ```

### **Scenario 2: Creator Objection Handling**

1. **Creator Objects**
   ```bash
   POST /api/curation/handle-objection/vid123
   Creator: "@naturecreator"
   Reason: "I changed my mind about the compilation"
   ```

2. **System Response**
   - Video immediately moved to removed/ folder
   - Creator relationship updated
   - Audit trail maintained

### **Scenario 3: Flagged Content Review**

1. **Flag for Review**
   ```bash
   POST /api/curation/flag/vid123
   Reason: "Potential copyright issue needs review"
   Severity: "high"
   ```

2. **Review and Decide**
   - Video moved to flagged/ folder
   - Review process initiated
   - Final decision: curate or remove

## Directory Structure

```
downloaded_videos/
├── pending/           # Videos awaiting curation review
│   ├── creatorexample1/
│   │   ├── vid123.mp4
│   │   └── vid456.mp4
│   └── creatorexample2/
│       └── vid789.mp4
├── curated/           # Approved videos ready for use
│   ├── creatorexample1/
│   │   ├── vid123.mp4
│   │   └── vid123_notes.txt
│   └── creatorexample2/
│       └── vid789.mp4
├── removed/           # Videos removed due to objections
│   ├── vid456_removed.mp4
│   └── vid456_removal.txt
├── flagged/           # Videos under review
│   ├── creatorexample3/
│   │   ├── vid999.mp4
│   │   └── vid999_flag.txt
└── download_overrides/ # Audit trail for OK overrides
    ├── vid123_override.json
    └── vid456_override.json
```

## API Integration with Frontend

### **Dashboard Integration**

Add curation status to main dashboard:

```javascript
// In Dashboard.jsx
const [curationStatus, setCurationStatus] = useState(null);

useEffect(() => {
  fetchCurationStatus();
}, []);

const fetchCurationStatus = async () => {
  const response = await api.get('/api/curation/status');
  setCurationStatus(response.data.curation_summary);
};
```

### **Video Management Interface**

Create interface for managing downloaded videos:

```javascript
// Download management component
const DownloadManager = () => {
  const [videos, setVideos] = useState([]);
  const [statusFilter, setStatusFilter] = useState('all');
  
  const downloadVideo = async (videoId, reason) => {
    await api.post(`/api/ok-override/${videoId}`, { reason });
    fetchVideos();
  };
  
  const curateVideo = async (videoId, notes) => {
    await api.post(`/api/curation/curate/${videoId}`, { notes });
    fetchVideos();
  };
  
  return (
    <div>
      <h2>Video Curation Management</h2>
      <div>
        <h3>OK Override Download</h3>
        <input placeholder="Video ID" />
        <input placeholder="Reason for override" />
        <button onClick={() => downloadVideo(videoId, reason)}>
          Download with OK Override
        </button>
      </div>
    </div>
  );
};
```

## Best Practices

### **1. Always Document Override Reasons**
```javascript
// Good
{
  "reason": "Pre-curation for quality assessment - potential compilation candidate"
}

// Bad
{
  "reason": "OK override"
}
```

### **2. Prioritize Creator Cooperation**
- Send permission requests immediately after curation
- Respect creator decisions promptly
- Maintain positive relationships

### **3. Use Batch Operations Wisely**
- Download related videos together
- Curate in batches by theme
- Process objections quickly

### **4. Monitor Storage Usage**
- Regular cleanup of removed videos
- Archive old compilations
- Monitor disk space

## Compliance & Audit

### **Audit Trail**
Every OK override action is logged with:
- Video ID and timestamp
- Operator identity (in production)
- Reason for override
- Current status

### **Creator Rights Protection**
- Automatic permission request system
- Immediate removal on objection
- Transparent attribution
- No permanent downloads without permission

### **Data Retention**
- Removed videos: Kept for 30 days then permanently deleted
- Flagged videos: Kept until review complete
- Audit logs: Retained for 1 year
- Curated videos: Kept as long as creator permission granted

## Emergency Procedures

### **Mass Creator Objections**
```bash
# If multiple creators object at once
POST /api/curation/handle-objection/{video_id}
# Process each objection individually
# Review compilation plans and remove affected videos
```

### **Storage Issues**
```bash
# Check curation status
GET /api/curation/status
# Clean up removed videos older than 30 days
# Archive old compilations to external storage
```

### **System Issues**
```bash
# Flag problematic content
POST /api/curation/flag/{video_id}
# Review and resolve issues
# Maintain audit trail
```

## Summary

The OK Override system provides you with:

✅ **Download Capability**: Pre-curate videos for quality assessment  
✅ **Creator Cooperation**: Automatic permission requests and respect for objections  
✅ **Audit Trail**: Complete logging of all override decisions  
✅ **Flexible Management**: Easy curation, removal, and flagging  
✅ **Compliance**: Creator rights protection and transparent processes  

This system balances your need for content curation with creator rights and cooperation, ensuring you can create high-quality compilations while maintaining positive creator relationships.