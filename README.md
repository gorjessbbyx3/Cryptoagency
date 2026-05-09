# SellMySkill

**Turn any skill into a side-hustle business — powered by 8 specialized AI agents.**

SellMySkill takes a single sentence describing what you're good at and produces a complete, ready-to-launch business kit: landing page copy, pricing tiers, a 30-day social calendar, pitch deck, storefront guide, sales tracking setup, a business setup checklist, and email templates.

---

## How It Works

1. **Describe your skill** — tell the platform what you do (e.g. "I design logos for small restaurants")
2. **AI team gets to work** — 8 agents research your market, build your pricing strategy, write your copy, and package everything into a kit
3. **Review your kit** — browse all 8 deliverables in a tabbed view, tick off checklist items as you complete them, copy or download anything
4. **Launch** — use the ready-made content across your website, social media, and outreach

---

## The AI Team

| Agent | Role | What they deliver |
|-------|------|-------------------|
| **Alex** | Team Leader | Coordinates the full kit, phase planning, delegation |
| **Maya** | Market Research | Competitor analysis, pricing benchmarks, audience insights |
| **Jordan** | Product Strategy | 3-tier pricing model, pitch deck outline |
| **Sam** | Core Builder | Sales tracking system, storefront setup guide |
| **Riley** | Launch Ops | Business setup checklist, EIN steps, platform picks |
| **Casey** | Quality & Compliance | Reviews every deliverable, legal basics |
| **Taylor** | Growth & Marketing | Landing page copy, 30-day social calendar, email templates |
| **Morgan** | Business Ops | Financial setup basics, operational processes |

---

## The Kit (8 Deliverables)

| Tab | What you get |
|-----|-------------|
| Landing Page | Hero headline, subheadline, benefit bullets, CTA, social proof block |
| Pricing Tiers | Starter / Growth / Premium packages with names, prices, features |
| Social Calendar | 30 days of platform-specific posts mapped to your offer |
| Pitch Deck | 10-slide outline with speaker notes for investor or client pitches |
| Storefront Guide | Platform-by-platform setup guide (Gumroad, Fiverr, Etsy, etc.) |
| Sales Tracking | Spreadsheet schema, key metrics, weekly review ritual |
| Setup Checklist | Step-by-step business registration, banking, and tools checklist |
| Email Templates | Welcome, follow-up, proposal, and re-engagement sequences |

Checklist progress is saved per user. Copy any section to clipboard or download the full kit as a text file.

---

## Views

### Home
Hero with "Launch My Hustle" CTA, live stats (hustles launched, in progress, kits complete), your active missions, and the full agent team roster.

### My Hustles
All your missions with current status, a progress bar, and direct links to the chat or completed kit.

### Mission Chat
Real-time conversation with the AI team. Watch agents coordinate, debate approaches, and report progress. Approve the plan to move into execution.

### 3D Office
Animated isometric office where each agent has a desk. Agents walk between offices to collaborate, speech bubbles show live messages, and the meeting room activates during planning. Click any agent for their current task and latest thinking.

### Kit View
Tabbed delivery view for the finished business kit with copy, download, and checklist tracking.

---

## Tech Stack

- **Frontend**: Vue 3 + Vite, Composition API, vue-router
- **Backend**: FastAPI (Python 3.12), PostgreSQL
- **AI**: OpenAI `gpt-4o-mini` with skill-specific template fallbacks
- **Auth**: JWT-based authentication

---

## Project Structure

```
SellMySkill/
  frontend/
    src/pages/        HomeView, MissionsView, MissionChatView, KitView, MissionOffice3DView
    src/components/   AgentOffice3D (reusable 3D scene), Sidebar
    src/router/       Route definitions
  server/
    routes/           missions.py — all mission + kit API endpoints
    services/         mission_service.py — kit generation, agent definitions
    db.py             Schema: users, missions, mission_messages, mission_kits, mission_checklist_items
  server_main.py      FastAPI app entry point
```

---

## Running Locally

### Prerequisites

- Python 3.12+
- Node.js 18+
- PostgreSQL
- `uv` package manager

### Install

```bash
# Backend
uv sync

# Frontend
cd frontend && npm install
```

### Configure

Create a `.env` file with:

```
DATABASE_URL=postgresql://...
OPENAI_API_KEY=sk-...
JWT_SECRET=your-secret-here
```

### Run

```bash
# Backend
python3 server_main.py --host 0.0.0.0 --port 8000

# Frontend (separate terminal)
cd frontend && npm run dev
```

Frontend runs on [http://localhost:5000](http://localhost:5000) and proxies `/api` to the backend.

---

## License

See [LICENSE](./LICENSE) for details.
