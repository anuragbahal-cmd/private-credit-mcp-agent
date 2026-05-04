# Private Credit Risk Assessment Agent 🤖

An AI-powered MCP (Model Context Protocol) agent that autonomously assesses 
credit risk for private borrowers using only public data sources.

Built to demonstrate agentic AI architecture for financial services use cases.

## What It Does

Given a company name, the agent autonomously:
1. Fetches current macro context (Fed Funds Rate, IG credit spreads) from FRED
2. Retrieves 10-K financial statements from SEC EDGAR
3. Calculates key credit ratios (leverage, interest coverage)
4. Synthesizes a structured credit memo with a synthetic risk rating

## Architecture
User Query
│
▼
Claude AI Agent (Orchestrator)
│
├── get_macro_context()     → FRED API (Federal Reserve)
├── get_company_financials() → SEC EDGAR API
└── assess_credit_risk()    → Rules engine + LLM synthesis
│
▼
Credit Memo Output
(Risk Rating: LOW / MEDIUM / HIGH)
## MCP Tools

| Tool | Data Source | Output |
|------|------------|--------|
| `get_macro_context()` | FRED API | Fed rate, credit spreads |
| `get_company_financials()` | SEC EDGAR | Revenue, debt, EBITDA, ratios |
| `assess_credit_risk()` | Internal | Synthetic risk rating + memo |

## Demo Companies

| Company | Ticker | Risk Rating |
|---------|--------|-------------|
| Pfizer Inc | PFE | MEDIUM RISK |
| Ford Motor Company | F | HIGH RISK |
| AT&T Inc | T | LOW RISK |

## Tech Stack

- **AI Agent:** Claude claude-sonnet-4-20250514 (Anthropic)
- **MCP Framework:** FastMCP
- **Data Sources:** SEC EDGAR (free), FRED Federal Reserve (free API)
- **Runtime:** Python 3.11
- **Demo UI:** Vanilla HTML/CSS/JS

## Quick Start

```bash
git clone https://github.com/anuragbahal-cmd/private-credit-mcp-agent.git
cd private-credit-mcp-agent
python3.11 -m venv venv
source venv/bin/activate
pip install fastmcp anthropic httpx python-dotenv
cp .env.example .env  # Add your API keys
open demo/index.html  # Launch demo UI
```

## Use Case Context

Private credit markets have limited public data on borrowers. This agent 
demonstrates how an MCP-based architecture can:

- Autonomously gather and synthesize public financial data
- Apply credit analysis frameworks at scale
- Surface risk flags and recommendations in seconds vs. days
- Serve as a co-pilot for credit analysts at banks, asset managers, 
  and insurance groups

## Author

**Anurag Bahal** — Cloud, AI & Enterprise Transformation Leader  
[LinkedIn](https://linkedin.com/in/anuragbahal)