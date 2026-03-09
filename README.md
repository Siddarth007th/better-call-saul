# SaulGPT: Legal AI Assistant for Indian Law
Team: Better Call Saul. Hackathon: ImpactNexus '26 Agentathon, SRM Ramapuram.

## Overview
SaulGPT is a specialized legal AI assistant for Indian legal professionals. It uses a RAG pipeline over Indian legal statutes like BNS, IPC, and the Constitution. This provides precise, cited legal information and procedural guidance.

## Architecture
```
[ Frontend (Next.js 15) ] <-> [ Backend (FastAPI) ] <-> [ Ollama (Llama 3.1 8B) ]
                                     |
                                     v
                            [ pgvector (PostgreSQL) ]
```

## Tech Stack
- Frontend: Next.js 15, Tailwind CSS, Shadcn/UI, Vercel AI SDK.
- Backend: FastAPI, LangChain, SQLAlchemy, pgvector.
- ML: Ollama, Llama 3.1 8B (Fine-tuned via QLoRA), BAAI/bge-base-en-v1.5 (Embeddings).
- Database: PostgreSQL with pgvector extension.
- Infrastructure: Docker Compose, Bun.

## Setup Instructions
1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd munna-work
   ```
2. Start the database:
   ```bash
   docker compose -f docker/docker-compose.yml up -d
   ```
3. Ingest legal data:
   ```bash
   cd backend
   pip install -r requirements.txt
   python scripts/ingest.py
   ```
4. Create the SaulGPT model:
   ```bash
   cd ../ml
   ollama create saulgpt -f Modelfile
   ```
5. Start the backend:
   ```bash
   cd ../backend
   uvicorn app.main:app --port 8000
   ```
6. Start the frontend:
   ```bash
   cd ../frontend
   bun install
   bun run dev
   ```

## Demo Queries
- "What is the punishment for murder under BNS?"
- "Draft a bail application for theft under Section 303 BNS."
- "What are the fundamental rights under the Indian Constitution?"

## Team Members
- [Member 1]
- [Member 2]
- [Member 3]
- [Member 4]
