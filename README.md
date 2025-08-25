```markdown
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
    A[User Request] -->|POST: text + tone| B(API Server)
  end

  subgraph Backend
    B[FastAPI Server] -->|Submit job to queue| C[Celery Task Queue]
    C -->|Worker picks task| D[Celery Worker Process]
    D -->|Calls Gen AI Model| E[Generative AI API]
    E -->|Returns rewritten text| D
    D -->|Saves result & caches| F[Redis Cache]
    F --> B
  end

  B -->|GET: task status/result| A

  style A fill:#f9f,stroke:#333,stroke-width:2px
  style B fill:#bbf,stroke:#333,stroke-width:2px
  style C fill:#ffd,stroke:#333,stroke-width:2px
  style D fill:#f99,stroke:#333,stroke-width:2px
  style E fill:#afa,stroke:#333,stroke-width:2px
  style F fill:#fea,stroke:#333,stroke-width:2px
```

1. **User sends** a POST request with the original text and desired tone to `/rewrite/submit`.
2. The FastAPI app **checks Redis cache** for existing rewritten text.
3. If no cache hit, FastAPI **submits a Celery background task** for rewriting.
4. Celery worker **fetches the task**, calls the generative AI API with a specialized prompt.
5. The rewritten text is **cached in Redis** and the task marked complete.
6. User polls `/rewrite/status/{task_id}` for completion and obtains rewritten result.

---

## API Endpoints

| Endpoint                | Method | Request Body                          | Response                         | Description                         |
| ----------------------- | ------ | ----------------------------------- | --------------------------------|----------------------------------- |
| `/rewrite/submit`       | POST   | `{ "text": "", "tone": "" }`        | `{ "status": "pending", "task_id": "", "result": null }` or cached result | Submit text for tone rewriting (async) |
| `/rewrite/status/{id}`  | GET    | None                               | `{ "status": "pending/completed/failed", "task_id": "", "result": "" }` | Get task processing status and result |

---

## Installation & Running Locally

### Prerequisites

- Docker & Docker Compose installed
- `.env` file with your API keys, e.g.:
  ```
  OPENAI_API_KEY=your-api-key
  REDIS_URL=redis://redis:6379/0
  ```

### Steps

1. Clone repo:
   ```
   git clone https://github.com/yourusername/tone-rewriter-service.git
   cd tone-rewriter-service
   ```

2. Build and launch the app stack:
   ```
   docker-compose up --build
   ```

3. Open [http://localhost:8000/docs](http://localhost:8000/docs) to explore the interactive API docs.

---

## Folder Structure

```
tone-rewriter/
├── app/
│   ├── main.py           # FastAPI app & endpoints
│   ├── worker.py         # Celery tasks
│   ├── schemas.py        # Pydantic models
│   ├── ai_inference.py   # Gen AI integration logic
│   └── cache.py          # Redis caching utilities
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .env                 # Environment variables with API keys and Redis URL
```

---

## Caching Logic

- Before processing a new rewrite request, the service checks Redis cache for existing results keyed by a hash of (`text + tone`).
- Cached results are returned immediately with no new AI calls.
- Cache entries expire after 1 hour (configurable), balancing freshness & cost.
- This improves throughput by reducing duplicate work and lowers API usage costs.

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
```

### Response

```
{
  "status": "pending",
  "task_id": "a1b2c3d4e5",
  "result": null
}
```

---

### Check Status

```
GET /rewrite/status/a1b2c3d4e5
```

### Response (when ready)

```
{
  "status": "completed",
  "task_id": "a1b2c3d4e5",
  "result": "Could you please send it at your earliest convenience?"
}
```

---

## Deployment Tips

- Replace `OPENAI_API_KEY` in `.env` for the production key.
- Ensure Redis is accessible to both FastAPI and Celery workers.
- Use a hosted Redis service for better reliability at scale.
- Monitor Celery workers and queues for bottlenecks.
- Ideally deploy on platforms supporting containers (Fly.io, Render, AWS ECS).

---

## Future Enhancements

- Support more tone variants with custom prompts.
- Add user authentication and rate limiting.
- Provide real-time WebSocket updates for task progress.
- Extend to multiple Gen AI providers gracefully.

---

## License

MIT License © 2025 YourName

---

If you need any help setting up or extending the service, feel free to open an issue or contact me.

---
```