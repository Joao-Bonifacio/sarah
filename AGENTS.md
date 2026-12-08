# Sarah Voice Assistant

## Project Overview

Sarah is a voice-based English tutor assistant for Brazilian beginners, built as a monorepo with multiple deployment targets.

**Architecture Layers:**
- `apps/cli/` - Interactive Python terminal app (standalone desktop)
- `apps/bot/` - FastAPI backend (STT/LLM/TTS microservices)
- `packages/shared/` - Zod TypeScript schemas (`@sarah/shared`)
- `packages/config/` - Shared configs (`@sarah/config`)

**Future expansion:** Next.js PWA (web), NestJS API gateway (orchestration)

## Development Rules

### Git & Commits

- **Never commit automatically** - always ask before committing
- Commit messages in English, conventional format: `feat:`, `fix:`, `chore:`
- Commit only complete, tested features
- Current state: all monorepo work in unstaged changes (by design)

### Python (apps/cli, apps/bot)

**Core Dependencies:**
- Faster Whisper (STT) - model: `small.en` or `base`
- Ollama (LLM) - model: `qwen2.5:7b-instruct`
- Kokoro TTS (future, currently stub)
- SoundDevice + SoundFile (audio I/O)

**Key Behaviors:**
- Ollama auto-start managed by `apps/cli/src/chat.py` - never ask user to run `ollama serve`
- LLM context window: `MAX_HISTORY_MESSAGES=10` (truncate old messages)
- Microphone cache: `.mic_device` file (git-ignored, stores detected device)
- Python ≥3.11 required

### TypeScript (packages/*)

**Tech Stack:**
- Zod for all runtime validation schemas
- Next.js ≥16, React ≥19 (future web PWA)
- ESLint + Prettier shared configs from `@sarah/config`
- pnpm ≥9 for workspaces

**Naming Convention:**
- All packages: `@sarah/*` scope
- Example: `@sarah/shared`, `@sarah/config`, `@sarah/ui`

### Testing

**Python:**
- pytest for all tests
- Coverage: 80% minimum

**TypeScript:**
- vitest for packages
- Coverage: 80% minimum

**Run before committing:**
```bash
# Python
pytest apps/cli/tests
pytest apps/bot/tests

# TypeScript
pnpm test
```

### File Organization

**Superpowers Artifacts:**
- All agent-generated files → `.agents/` (git-ignored)
- Specs/plans → `.agents/docs/superpowers/`
- Never create files outside `.agents/` for agent work

**Workspace config:** `.superpowers.json` enforces this structure

### Error Handling

**Python Services (apps/bot):**
- Faster Whisper transcription failure → graceful fallback message
- Ollama connection error → 503 Service Unavailable
- Timeouts: LLM 60s/chunk, transcription 30s, TTS 45s

**AI Engine Health:**
- GET `/health` validates models loaded
- Status: `{status: "ok", models: {whisper, ollama, tts}}`

## Design Decisions

**Why Python for AI backend (apps/bot)?**
- Native ecosystem: faster-whisper, ollama, kokoro all Python-first
- Mature ML/AI libraries
- FastAPI for performant async REST

**Why monorepo?**
- Shared TypeScript schemas across web/mobile/API
- Single source of truth for data models
- Unified build/test pipeline

**Why MAX_HISTORY_MESSAGES=10?**
- Ollama context window typically 4K-8K tokens
- 10 messages (~5 user+assistant pairs) fits comfortably
- Full conversation history preserved in DB/IndexedDB, only context window truncated

## Common Pitfalls

- ❌ Don't commit without asking
- ❌ Don't manually start `ollama serve` - auto-start handles it
- ❌ Don't create Superpowers files outside `.agents/`
- ✅ Run tests before committing
- ✅ Use Zod schemas from `@sarah/shared` for all validation
- ✅ Keep LLM history truncation at MAX_HISTORY_MESSAGES=10

## Quick Reference

**Install dependencies:**
```bash
# Root (TypeScript packages)
pnpm install

# Python apps (shared conda env)
conda env create -f environment.yml  # First time only (installs requirements.txt)
conda activate sarah
pip install -r requirements.txt      # All Python deps (CLI + Bot)
```

**Start CLI:**
```bash
conda activate sarah
cd apps/cli
python sarah.py
# Ollama auto-starts if not running
```

**Run AI Engine (FastAPI):**
```bash
conda activate sarah
cd apps/bot
uvicorn app.main:app --reload
```

**Test everything:**
```bash
pnpm test                    # TypeScript packages
pytest apps/cli/tests        # CLI tests
pytest apps/bot/tests        # AI Engine tests
```
