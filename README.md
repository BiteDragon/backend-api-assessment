# Backend Assignment - FastAPI + Elasticsearch + Redis

This project demonstrates backend API development, data processing, and cloud integration simulation.

## Prerequisites

- Docker
- Docker Compose

## Quick Start

1. **Clone the repository and navigate to project directory**
  ```bash
    git clone https://github.com/BiteDragon/backend-api-assessment.git
    cd backend-api-assessment
  ```
2. **Add sample dataset**
    - The project includes a sample e-commerce dataset (data/raw.csv). To verify:
      ```bash
          ls data/raw.csv
      ```
   - Optional: You can replace it with your own CSV file (5K+ rows recommended) by placing it in the data/ directory as raw.csv.

3. **Start all services**
   ```bash
   docker-compose up --build
   ```
   ***IMPORTANT:*** Please wait for all services to initialize (60-90 seconds)
      Elasticsearch takes time to start up. You'll see the following sequence:
      ✅ All services are ready when you see: Application startup complete
      Note: If FastAPI restarts a few times initially, this is normal - it's waiting for Elasticsearch to be fully ready.
      1. Verify Services are Running
      Open new terminal and check:
      ```bash Check Elasticsearch
      curl http://localhost:9200
      ```

      2. ***Check Redis:***
      ```bash
      docker exec -it redis redis-cli ping
      ```
        Should return: PONG

      ***Check FastAPI***
      ```bash
      curl http://localhost:8000/api/status/status
      ```
      Should return: {"status":"running","timestamp":"..."}

4. **Wait for services to be ready** (approximately 30-60 seconds)
   - Elasticsearch: http://localhost:9200
   - Redis: http://localhost:6379
   - FastAPI: http://localhost:8000

5. **Access API Documentation**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Project Structure

```
project/
├── api/
│   ├── main.py                 # FastAPI application entry point
│   ├── config/
│   │   ├── settings.py         # Configuration settings
│   │   ├── elasticsearch.py    # Elasticsearch client setup
│   │   └── redis_client.py     # Redis client with caching
│   ├── models/
│   │   └── user.py             # Pydantic models for validation
│   ├── routers/
│   │   ├── status.py           # Status endpoint
│   │   └── users.py            # User CRUD endpoints
│   └── services/
│       └── user_service.py     # Business logic for users
├── data/
│   ├── raw.csv                 # Input dataset (you need to add this)
│   ├── process_data.py         # ETL script
│   ├── processed_output.csv    # Output after processing
│   └── processed_output.parquet # Parquet format output
├── s3_simulation.py            # S3 upload simulation
├── docker-compose.yml          # Docker services configuration
├── Dockerfile                  # API container setup
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Module 1: API Endpoints

### 1. Status Endpoint
```bash
curl http://localhost:8000/api/status
```
Response:
```json
{
  "status": "running",
  "timestamp": "2025-11-25T10:30:45.123456+00:00"
}
```

### 2. Create User
```bash
curl -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "role": "developer"
  }'
```

### 3. Get User by Email
```bash
curl http://localhost:8000/api/users/john@example.com
```

## Module 2: Data Processing

Run the ETL script:

```bash
# Inside the container
docker exec -it fastapi_app python data/process_data.py

# Or locally if you have Python installed
python data/process_data.py
```

**What it does:**
- Removes duplicate rows
- Handles missing values (numeric: median, categorical: mode or 'Unknown')
- Converts date columns to datetime format
- Exports to CSV and Parquet formats

## Module 3: S3 Simulation

Test the S3 upload simulation:

```bash
# Inside the container
docker exec -it fastapi_app python s3_simulation.py

# Or locally
python s3_simulation.py
```

Example output:
```
File processed_output.csv successfully uploaded to S3://test-bucket/processed_output.csv
File processed_output.parquet successfully uploaded to S3://test-bucket/processed_output.parquet
```

## Technology Stack

- **FastAPI**: Modern web framework for building APIs
- **Elasticsearch**: Search and indexing engine for user data
- **Redis**: In-memory cache for faster data retrieval
- **Pandas**: Data processing and transformation
- **Docker**: Containerization for easy deployment

## Design Choices & Rationale

### Database Selection
- **Elasticsearch**: Chosen for its powerful full-text search capabilities and ability to handle user queries efficiently. It provides fast indexing and retrieval, making it ideal for scenarios where users need to be searched by various fields (name, email, role). The document-oriented nature fits well with user data storage.
- **Redis**: Implemented as a caching layer to reduce database load and improve response times. With a 1-hour TTL, frequently accessed user data is served from memory, significantly reducing Elasticsearch queries for repeat requests.

### Data Processing Decisions

**Handling Missing Values:**
- **Critical identifiers (Customer ID, Order ID)**: Rows dropped when these are missing, as they cannot be meaningfully imputed and are essential for data integrity
- **Numeric columns**: Filled with median values to maintain statistical distribution and avoid skewing data with outliers
- **Categorical columns**: Filled with mode (most frequent value) to preserve data patterns. If no mode exists, used 'Unknown' as a placeholder
- **Rationale**: Different strategies for different data types - drop when essential, impute when recoverable

**Duplicate Removal:**
- Applied before other processing to ensure accurate statistics for imputation
- Used pandas `drop_duplicates()` to identify and remove exact duplicate rows
- Prevents data skewing and maintains data integrity

**Date Handling:**
- Automatically detected columns containing 'date' or 'time' in names
- Converted to proper datetime format for temporal analysis and sorting
- Used `errors='coerce'` to handle malformed dates gracefully

### Why Docker?
- **Consistency**: Ensures the application runs identically across all environments
- **Easy Setup**: Single command deployment without manual dependency installation
- **Service Orchestration**: Docker Compose manages multi-container setup with proper networking and dependencies
- **Portability**: Can be deployed anywhere Docker is supported


## Features Implemented

✅ Clean modular structure (routers, models, services, config)  
✅ Pydantic validation for request/response models  
✅ Exception handling with appropriate HTTP status codes  
✅ Elasticsearch indexing for all users  
✅ Redis caching layer for improved performance  
✅ ETL pipeline with duplicate removal and missing value handling  
✅ Multiple export formats (CSV and Parquet)  
✅ S3 upload simulation with proper error handling  
✅ Docker Compose for easy deployment  
✅ Health checks for all services  

## Stopping the Services

```bash
docker-compose down
```

To remove volumes as well:
```bash
docker-compose down -v
```

## Notes

- User data is cached in Redis for 1 hour (3600 seconds)
- Elasticsearch creates an index named `users` on startup
- Email is used as the unique identifier for users
- All timestamps are in UTC format
