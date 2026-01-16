# HRBot

## Project Overview

HRBot is a ChatBot Assistant that provides answers to users based on internal HR documents.  
The system uses a Retrieval-Augmented Generation (RAG) pipeline to process documents, store vector embeddings, and generate responses from an LLM.

**Key Features:**
- 🔒 **100% Data Confidentiality** - Local Llama model (or OpenAI for testing)
- 📄 **RAG Pipeline** - Vector search across documents
- 🚀 **Optimized Build** - Cached dependencies for fast startup
- 🔄 **Flexibility** - Easy switching between Ollama and OpenAI

---

## 📖 User Flow

1. Admin uploads PDF documents via the admin interface.
2. The backend extracts text from the PDFs, splits it into chunks, and generates embeddings.
3. The chunks and embeddings are stored in a PostgreSQL database using the pgvector extension.
4. A user submits a question through the chat interface.
5. The system normalizes the user input, generates an embedding for the query, and performs a vector search.
6. The most relevant chunks are retrieved and combined into a prompt.
7. The prompt is sent to an LLM, which generates the final answer.
8. The response is returned and displayed to the user.

## Project Architecture

```text
hr-bot/
├── backend/
│   ├── routes/
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── query.py
│   │   └── session.py
│   ├── services/
│   │   ├── llm_service.py
│   │   ├── query_service.py
│   │   ├── chunker.py
│   │   ├── embeddings.py
│   │   ├── parser.py
│   │   └── database/
│   │       ├── document_service.py
│   │       ├── chunk_service.py
│   │       ├── user_service.py
│   │       └── user_session_service.py
│   ├── clients/
│   │   ├── llm_client.py (abstract)
│   │   ├── ollama_llm_client.py
│   │   └── openai_llm_client.py
│   ├── database/
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   ├── chunk.py
│   │   │   └── user_session.py
│   │   ├── repositories/
│   │   │   ├── user_repository.py
│   │   │   ├── document_repository.py
│   │   │   ├── chunk_repository.py
│   │   │   └── user_session_repository.py
│   │   ├── engine.py
│   │   ├── session.py
│   │   └── init.py
│   ├── auth/
│   │   ├── microsoft_oauth.py
│   │   └── token_parser.py
│   ├── prompts/
│   │   ├── prompt_builder.py
│   │   └── default_prompt_builder.py
│   ├── utils/
│   │   ├── db_connection.py
│   │   ├── normalize_input.py
│   │   └── redis_client.py
│   ├── app.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatView.tsx
│   │   │   ├── ChatMessage.tsx
│   │   │   ├── ChatInput.tsx
│   │   │   ├── Header.tsx
│   │   │   ├── AdminPanel.tsx
│   │   │   ├── UserMenu.tsx
│   │   │   ├── LanguageSwitcher.tsx
│   │   │   ├── ThinkingIndicator.tsx
│   │   │   ├── TypingBotMessage.tsx
│   │   │   └── LogoutScreen.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.tsx
│   │   │   └── useLanguage.tsx
│   │   ├── api/
│   │   │   └── client.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── constants.ts
│   ├── index.html
│   ├── vite.config.ts
│   └── package.json
├── database/
│   └── scripts/
│       └── init.sql
├── ollama/
│   └── entrypoint.sh
```

## Technology Stack

**Backend:**
- FastAPI (web framework)
- SQLAlchemy (ORM)
- PostgreSQL + pgvector (vector database)
- Redis (session management)
- LangChain (text processing)
- Sentence Transformers (embeddings)

**Frontend:**
- React (UI framework)
- TypeScript
- Vite (build tool)

**LLM Options:**
- Ollama + Llama (local, confidential)
- OpenAI GPT (cloud, for development)

---

## Getting Started with Docker

HRBot uses Docker for deployment with optimized builds. Choose between local Llama (production) or OpenAI (development).

### Quick Start

#### Step 1: Build Base Image (Run Once)

```powershell
.\start.ps1 build-base
```

**What it does:**
- Creates a base Docker image with heavy ML dependencies
- Takes ~5-10 minutes
- Subsequent runs will be fast due to caching

---

#### Step 2: Run the Project

**With Local Ollama (Production/Testing):**
```powershell
.\start.ps1 ollama
```
- ✅ Local Llama model
- ✅ Full data confidentiality
- ⚠️ Requires GPU with ~4GB VRAM

**With OpenAI (Weak Laptops):**
```powershell
.\start.ps1 openai
```
- ✅ No GPU required
- ✅ Faster for development
- ⚠️ Requires OPENAI_API_KEY in .env

---

#### Step 3: Stop the Project

**Simple stop:**

```powershell
.\stop.ps1
```

**Stop and remove Docker volumes:**

⚠️ **Warning:** This command removes all Docker volumes associated with the project.
All persisted data will be permanently deleted.
Do **not** use this in production environments.

```powershell
.\stop.ps1 -RemoveVolume
```
---

## Configuration

### Environment Variables (.env)

**For Local Ollama:**
```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_MODEL=llama3.2:3b-instruct-q4_K_M
```

**For OpenAI:**
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
```

### Recommended Ollama Models

| Model | Size | VRAM | Quality | Use Case |
|-------|------|------|---------|----------|
| `llama3.2:3b-instruct-q4_K_M` | 2 GB | 4 GB | ⭐⭐⭐ | **Recommended** |
| `llama3.2:8b` | 4.7 GB | 6 GB | ⭐⭐⭐⭐ | Better quality |
| `qwen2.5:7b` | 4.7 GB | 6 GB | ⭐⭐⭐⭐ | Multilingual |

---

## Useful Commands

### Ollama Verification

```powershell
# View logs
docker logs -f hrbot_ollama

# Check loaded models
curl http://localhost:11434/api/tags

# Test generation
curl http://localhost:11434/api/generate -d "{\"model\":\"llama3.2:3b-instruct-q4_K_M\",\"prompt\":\"Hello!\"}"
```

### Rebuild Base Image

If you change `requirements-base.txt`:

```powershell
.\start.ps1 build-base
```

### View Container Logs

```powershell
# Backend
docker logs -f hrbot_backend

# Frontend
docker logs -f hrbot_frontend

# Database
docker logs -f hrbot_postgres
```

---

## Docker Architecture

```text
hr-bot/
├── 📜 start.ps1              # Main launch script
├── 📜 stop.ps1               # Stop script
├── 📜 build-base-image.ps1   # Build base image (run once)
├── 📜 docker-compose.yml     # Main config (for reference)
├── 📂 docker/
│   ├── docker-compose.optimized.yml   # Run with Ollama
│   └── docker-compose.dev-openai.yml  # Run with OpenAI
├── 📂 backend/
│   ├── Dockerfile.base       # Base image with ML libraries
│   ├── Dockerfile.optimized  # Fast build (uses base)
│   ├── Dockerfile            # Standard build
│   └── ...
└── 📂 frontend/
    └── Dockerfile
```

### How It Works

1. **Base Image** (`Dockerfile.base`)
   - Contains all heavy dependencies (ML libraries, CUDA, etc.)
   - Built once and reused
   - Saves ~5-10 minutes per build

2. **Optimized Image** (`Dockerfile.optimized`)
   - Multi-stage build using the base image
   - Only copies application code
   - Very fast rebuild when code changes

3. **Launch Scripts**
   - `start.ps1` - Runs `docker-compose` with appropriate config
   - `stop.ps1` - Stops all containers
   - Auto-builds base image if missing

---

## Troubleshooting

**Ollama won't start:**
- Check Docker Desktop is running
- Verify GPU: `nvidia-smi`
- Check model is loaded: `docker logs hrbot_ollama`

**Backend error "No module named 'backend'":**
- Normal on first run
- Restart: `.\stop.ps1` then `.\start.ps1 ollama`

**Base image not found:**
- Run: `.\start.ps1 build-base`
- Script auto-builds if missing

**OpenAI not working:**
- Verify `OPENAI_API_KEY` in `.env`
- Verify `LLM_PROVIDER=openai` in `.env`

**Slow first generation:**
- Ollama loads model to GPU on first request (~10-30 sec)
- Subsequent requests will be fast

---

## For Your Team

**Developers with weak laptops:**
```powershell
.\start.ps1 openai
```
Use OpenAI for development - no GPU load.

**Before production:**
```powershell
.\start.ps1 ollama
```
Always test with local Ollama before release.

**Production deployment:**
- Use `.\start.ps1 ollama` only
- Full data confidentiality
- No external API calls

---

## Data Privacy

- ✅ **Ollama** - 100% local, no history stored
- ✅ **Backend** - doesn't log questions/answers
- ✅ **PostgreSQL** - only document metadata
- ⚠️ **OpenAI** - data sent to external API (**development only!**)
