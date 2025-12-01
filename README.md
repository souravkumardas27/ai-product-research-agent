# AI Product Research & Prototype Builder

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Google Gemini](https://img.shields.io/badge/Powered%20by-Google%20Gemini-4285F4)](https://ai.google.dev/)

**Google x Kaggle Capstone Project**

An enterprise-grade multi-agent system that automates product research and business analysis using Google Gemini AI.

---

## Problem Statement

Traditional product research faces several critical challenges:

- **Time-intensive**: Manual research takes 3-4 weeks per product idea
- **Expensive**: Professional consultants charge $10,000-$50,000 per report
- **Fragmented**: Data scattered across multiple sources requiring manual synthesis
- **Inconsistent**: Quality varies significantly between analysts and firms
- **Inaccessible**: Small businesses and startups cannot afford professional research

According to CB Insights, 42% of startups fail due to lack of market need. Entrepreneurs often waste months pursuing unviable ideas without proper validation. Enterprises spend millions annually on market research that could be automated.

---

## Solution

This system uses a multi-agent architecture to automate the entire product research workflow. Seven specialized AI agents work in parallel and sequential patterns to deliver comprehensive business reports in under 60 seconds.

### System Architecture

The orchestrator coordinates agents in four phases:

**Phase 1 (Parallel)**: Market Research Agent and Competitor Analysis Agent gather data simultaneously

**Phase 2 (Sequential)**: Pricing Model Agent uses market data to calculate optimal pricing

**Phase 3 (Parallel)**: Technical Feasibility Agent and Prototype Builder Agent work concurrently

**Phase 4 (Sequential)**: Aggregator Agent synthesizes all outputs into a final report

Optional Phase 5 uses a Research Loop Agent for iterative quality improvement.

---

## Agent Descriptions

### Market Research Agent
Analyzes market size (TAM/SAM/SOM), identifies trends, evaluates opportunities, and assesses target customer segments. Uses Google Search Tool and Trend Score Tool.

### Competitor Analysis Agent
Maps competitive landscape, identifies market gaps, analyzes competitor strengths/weaknesses, and recommends positioning strategy. Uses Competitor Scraper Tool.

### Pricing Model Agent
Calculates cost structures, generates tiered pricing models, performs break-even analysis, and optimizes profit margins. Uses Pricing Calculator Tool.

### Technical Feasibility Agent
Assesses engineering complexity, recommends technology stack, estimates development timeline, and identifies technical risks.

### Prototype Builder Agent
Generates landing page copy, designs UI structure, creates value propositions, and provides conversion optimization recommendations.

### Aggregator Agent
Synthesizes all research into a coherent business report with executive summary, viability score, and GO/NO-GO recommendation. Powered by Gemini 2.5 Flash for superior synthesis.

### Research Loop Agent
Iteratively refines research quality through multiple passes until quality threshold is met.

---

## Enterprise Value Proposition

### For Startups
- Validate ideas in minutes instead of weeks
- Save $10,000-$50,000 in consultant fees
- Reduce risk of building products nobody wants
- Accelerate time to market

### For Enterprises
- Scale research operations to analyze hundreds of ideas
- Reduce research costs by 95%
- Standardize quality across all analyses
- Enable product teams to move faster

### For Product Managers
- Get comprehensive market intelligence instantly
- Access competitor analysis on demand
- Receive data-driven recommendations
- Generate stakeholder-ready reports

---

## Technical Implementation

### Multi-Agent Orchestration

The system uses asyncio for concurrent execution. Market and Competitor agents run in parallel during Phase 1, reducing total execution time by 40-50% compared to sequential processing.

```python
# Parallel execution example
market_task = market_research_agent.research(product_idea)
competitor_task = competitor_analysis_agent.analyze(product_idea)

market_research, competitor_analysis = await asyncio.gather(
    market_task,
    competitor_task
)
```

Sequential phases ensure data dependencies are respected. The Pricing Agent requires market data, so it runs after Phase 1 completes.

### Custom Tools

Four custom tools provide specialized capabilities:

**Google Search Tool**: Performs web searches with rate limiting, parses structured results, includes news and trend analysis

**Competitor Scraper Tool**: Extracts competitor data including pricing, features, and market positioning (simulated for demonstration)

**Pricing Calculator Tool**: Calculates cost breakdowns, generates tiered pricing, performs margin analysis

**Trend Score Tool**: Analyzes historical trends, calculates momentum, predicts growth trajectories

### Memory Management

The Memory Bank implements context compaction to handle long prompts efficiently. It stores research by category with importance weighting for intelligent retrieval.

Session Service manages multi-user sessions with automatic expiration and cleanup.

---

## Performance Metrics

Based on evaluation across multiple test cases:

- Average execution time: 30-60 seconds
- API cost per analysis: approximately $0.50
- Success rate: >90%
- Quality score: 0.75+ average
- Parallel task execution: 4 concurrent agents
- Models used: Gemini 2.0 Flash, Gemini 2.5 Flash

---

## Installation

### Prerequisites
- Python 3.11 or higher
- Google AI API Key (obtain from https://makersuite.google.com/app/apikey)

### Setup

```bash
git clone https://github.com/yourusername/ai-product-research-agent.git
cd ai-product-research-agent

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

---

## Usage

### Command Line Interface

Basic usage:
```bash
python -m src.main "AI-powered task management app for remote teams"
```

With options:
```bash
python -m src.main "Mobile fitness app" \
  --product-type mobile_app \
  --target-market consumer \
  --enable-refinement \
  --output results.json
```

### Web Interface

Start the server:
```bash
python -m src.api
```

Access the web interface at http://localhost:8080/static/index.html

The interface provides real-time progress updates via Server-Sent Events as agents execute.

---

## Output Format

The system returns a structured JSON report:

```json
{
  "executive_summary": "High-level analysis and recommendations",
  "market_opportunity": {
    "market_size": "TAM/SAM/SOM estimates",
    "growth_potential": "5-year projections",
    "target_customers": "Detailed customer segments"
  },
  "competitive_analysis": {
    "key_competitors": "Top competitors with analysis",
    "market_gaps": "Identified opportunities",
    "positioning": "Recommended strategy"
  },
  "business_model": {
    "pricing_strategy": "Tiered pricing model",
    "revenue_projections": "3-year forecast",
    "profitability": "Break-even analysis"
  },
  "technical_strategy": {
    "tech_stack": "Recommended technologies",
    "development_timeline": "MVP to launch timeline",
    "team_requirements": "Required roles"
  },
  "overall_viability_score": 0.85,
  "recommendation": "GO/NO-GO with reasoning"
}
```

---

## Testing

Run unit tests:
```bash
pytest tests/ -v
```

Run evaluation suite:
```bash
python evaluation.py
```

The evaluation script tests three different product scenarios and measures quality, execution time, and success rate.

---

## Deployment

### Docker

Build and run:
```bash
docker build -t ai-product-agent .
docker run -p 8080:8080 -e GOOGLE_API_KEY=your_key ai-product-agent
```

### Google Cloud Run

Deploy to Cloud Run:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-product-agent
gcloud run services replace cloudrun.yaml
```

The system auto-scales from 0 to 10 instances based on load.

---

## Project Structure

```
ai-product-agent/
├── src/
│   ├── agents/          # Seven AI agents
│   ├── tools/           # Four custom tools
│   ├── memory/          # Memory bank and session service
│   ├── orchestrator.py  # Multi-agent coordinator
│   ├── main.py          # CLI entry point
│   ├── api.py           # FastAPI server
│   └── config.py        # Configuration management
├── frontend/            # Web interface
├── tests/               # Unit tests
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container configuration
└── README.md           # This file
```

---

## Configuration

Edit `.env` file:

```env
GOOGLE_API_KEY=your_api_key_here
FLASH_MODEL=gemini-2.0-flash
PRO_MODEL=gemini-2.5-flash
LOG_LEVEL=INFO
API_PORT=8080
```

---

## Use Cases

**Venture Capital**: Quickly evaluate startup pitches with standardized due diligence

**Product Teams**: Validate feature ideas before committing development resources

**Innovation Labs**: Rapidly test and iterate on new product concepts

**Consulting Firms**: Scale research capabilities and reduce analyst hours

**Startup Accelerators**: Provide portfolio companies with instant market validation

---

## Technical Decisions

**Why Gemini 2.0 Flash for most agents?**
Fast response times (under 5 seconds), cost-effective for parallel execution, sufficient quality for specialized tasks.

**Why Gemini 2.5 Flash for aggregation?**
Superior synthesis capabilities, better handling of complex contexts, higher quality final reports.

**Why parallel execution?**
Reduces total execution time by 40-50%, optimizes API usage, provides fault tolerance.

**Why in-memory sessions?**
Low latency, simple deployment, sufficient for current scale, can migrate to Redis if needed.

---

## Future Enhancements

- Add persistent storage with PostgreSQL
- Implement Redis caching layer
- Add user authentication and authorization
- Export reports to PDF and DOCX formats
- Support multiple languages
- Build advanced analytics dashboard
- Integrate with CRM systems

---

## License

This project is licensed under the MIT License. See LICENSE file for details.

---

## Acknowledgments

This project was developed as part of the Google x Kaggle Capstone program. It uses Google Gemini AI for language model capabilities and FastAPI for the web framework.

---

**Project Repository**: https://github.com/souravkumardas27/ai-product-research-agent

**Built for Google x Kaggle Capstone Project**
