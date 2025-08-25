# Tone Rewriter Backend Service

---

## Overview

This project is a **Tone Rewriter** backend service built with **FastAPI**, integrating a **Generative AI model** to transform input text into a specified tone (e.g., formal, casual, friendly). It demonstrates scalable backend design with **asynchronous job processing using Celery**, **caching with Redis**, and **containerized deployment using Docker and Docker Compose**.

---

## Features

- Rewrite text into various tones with AI prompt engineering.
- RESTful API with clear endpoints for submitting rewrite tasks and retrieving status/results.
- Async task processing to handle potentially slow AI model calls.
- Redis caching for repeated requests to optimize cost and speed.
- Fully containerized with Docker + docker-compose support.
- Designed for real-world scalability and easy deployment.

---

## Architecture & Workflow

```

flowchart TD
  subgraph Client
    A[User Request] --\>|POST: text + tone| B(API Server)
  end

  subgraph Backend
    B[FastAPI Server] --\>|Submit job to queue| C[Celery Task Queue]
    C --\>|Worker picks task| D[Celery Worker Process]
    D --\>|Calls Gen AI Model| E[Generative AI API]
    E --\>|Returns rewritten text| D
    D --\>|Saves result & caches| F[Redis Cache]
    F --\> B
  end

  B --\>|GET: task status/result| A

```

1. **User sends** a POST request with the original text and desired tone to `/rewrite/submit`.
2. The FastAPI app **checks Redis cache** for existing rewritten text.
3. If no cache hit, FastAPI **submits a Celery background task** for rewriting.
4. Celery worker **fetches the task**, calls the generative AI API with a specialized prompt.
5. The rewritten text is **cached in Redis** and the task marked complete.
6. User polls `/rewrite/status/{task_id}` for completion and obtains the rewritten result.

---

## API Endpoints

| Endpoint                | Method | Request Body                          | Response                         | Description                         |
| ----------------------- | ------ | ----------------------------------- | --------------------------------|----------------------------------- |
| `/rewrite/submit`       | POST   | `{ "text": "", "tone": "" }`        | `{ "status": "pending", "task_id": "", "result": null }` or cached result | Submit text for tone rewriting (async) |
| `/rewrite/status/{id}`  | GET    | None                               | `{ "status": "pending/completed/failed", "task_id": "", "result": "" }` | Get task processing status and result |

---

## Installation & Running Locally

### Prerequisites

- Docker & Docker Compose installed
- `.env` file with your API keys, e.g.:
  ```
  GROQ_API_KEY=your-api-key
  REDIS_URL=redis://redis:6379/0
  ```

### Steps

1. Clone repo:
   ```bash
   git clone [https://github.com/Akataruka/fixit_assignment.git](https://github.com/Akataruka/fixit_assignment.git)
   cd fixit_assignment
   ```

2. Build and launch the app stack:
   ```bash
   docker-compose up --build
   ```

3. Open [http://localhost:8000/docs](http://localhost:8000/docs) to explore the interactive API docs.

---

## Folder Structure

````

tone-rewriter/
├── app/
│   ├── main.py           \# FastAPI app & endpoints
│   ├── worker.py         \# Celery tasks
│   ├── schemas.py        \# Pydantic models
│   ├── ai\_inference.py   \# Gen AI integration logic
│   └── cache.py          \# Redis caching utilities
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .env                 \# Environment variables with API keys and Redis URL

```

---

## Caching Logic

- Before processing a new rewrite request, the service checks the Redis cache for existing results. The cache key is a hash of the combined `text + tone` input.
- If a match is found, the cached result is returned immediately without calling the AI model.
- Cache entries expire after 1 hour (configurable), which balances data freshness and cost optimization.
- This strategy significantly improves throughput for common requests and reduces API usage costs.

---

## Example Request & Response

### Submit Request

```

POST /rewrite/submit
Content-Type: application/json

{
  "text": "Can you send it soon?",
  "tone": "formal"
}

````

### Response (New Request)

```json
{
  "status": "pending",
  "task_id": "a1b2c3d4e5",
  "result": null
}
````

### Response (Cached Result)

```json
{
  "status": "completed",
  "task_id": "cached_result",
  "result": "Could you please send it at your earliest convenience?"
}
```

-----

### Check Status

```
GET /rewrite/status/a1b2c3d4e5
```

### Response (when ready)

```json
{
  "status": "completed",
  "task_id": "a1b2c3d4e5",
  "result": "Could you please send it at your earliest convenience?"
}
```

-----

## Deployment Tips

  - Remember to replace `GROQ_API_KEY` in your `.env` file with your production key.
  - Ensure Redis is accessible to both the FastAPI and Celery worker services.
  - For production, consider using a managed Redis service for better reliability and monitoring.
  - Monitor Celery worker logs and the queue for potential bottlenecks.
  - This service is designed to be deployed on platforms that support containerization (e.g., Fly.io, Render, AWS ECS).

----
