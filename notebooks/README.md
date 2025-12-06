# Jupyter Notebooks for Movies Review API

This directory contains Jupyter notebooks for data analysis and exploration of the Movies Review API data.

## Getting Started

1. Start the development environment with Jupyter:
```bash
make docker-dev
```

2. Access Jupyter Lab at: http://localhost:8888
   - Token: `movies-dev`

## Available Notebooks

### `data_exploration.ipynb`
- Basic data exploration of movies, reviews, and user interactions
- Statistical analysis of ratings and reviews
- Data visualization examples

### `recommendation_analysis.ipynb`
- Analysis of the tag-based recommendation system
- Performance metrics for recommendations
- Improvement suggestions

### `user_behavior_analysis.ipynb`
- User engagement patterns
- Review sentiment analysis
- Popular movies and genres analysis

## Database Connection

To connect to the PostgreSQL database from notebooks:

```python
import pandas as pd
from sqlalchemy import create_engine

# Database connection
DATABASE_URL = "postgresql://admin:admin123@postgres:5432/movies_review"
engine = create_engine(DATABASE_URL)

# Example query
df = pd.read_sql("SELECT * FROM movies LIMIT 10", engine)
```

## Redis Connection

To connect to Redis from notebooks:

```python
import redis

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

# Example usage
redis_client.ping()
```

## Useful Libraries

The Jupyter container includes:
- pandas
- numpy
- matplotlib
- seaborn
- plotly
- scikit-learn
- sqlalchemy
- psycopg2
- redis

## Tips

1. Use `%load_ext sql` for SQL magic commands
2. Use `%matplotlib inline` for inline plots
3. Save your work regularly
4. Use meaningful names for variables and functions
5. Add markdown cells to explain your analysis

## Example Analysis Queries

### Movies by Rating
```sql
SELECT 
    title,
    avg_rating,
    review_count
FROM movies 
WHERE review_count > 5
ORDER BY avg_rating DESC 
LIMIT 10;
```

### Popular Tags
```sql
SELECT 
    t.name,
    COUNT(*) as movie_count
FROM tags t
JOIN movie_tags mt ON t.id = mt.tag_id
GROUP BY t.name
ORDER BY movie_count DESC
LIMIT 10;
```

### User Activity
```sql
SELECT 
    DATE_TRUNC('month', created_at) as month,
    COUNT(*) as review_count
FROM reviews
GROUP BY month
ORDER BY month;
```
