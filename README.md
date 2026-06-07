<div align="center">
  <h1>🚀 Automated Cold Outreach Pipeline</h1>
  <p><i>A fully automated, end-to-end cold outreach system powered by Python.</i></p>

  ![Python](https://img.shields.io/badge/Python-3.12+-blue.svg?logo=python&logoColor=white)
  ![License](https://img.shields.io/badge/License-MIT-green.svg)
  ![Status](https://img.shields.io/badge/Status-Active-success.svg)
</div>

---

## 📖 Overview

Provide just **one company domain**, and the pipeline handles the entire cold outreach process automatically:
1. 🏢 **Finds similar companies**
2. 👔 **Identifies key decision-makers and their verified work emails (via Prospeo)**
3. 📬 **Dispatches personalized outreach at scale**

## 🏗️ Architecture

The system uses a robust service-layer pattern to chain three different external APIs together seamlessly.

```mermaid
graph TD
    User([👤 User Input: 1 Domain]) --> Apollo[🏢 Apollo.io Service]
    Apollo -->|POST /organizations/search| Companies[list: Similar Companies]
    Companies --> Prospeo[👔 Prospeo Service]
    Prospeo -->|POST /domain-search| Contacts[list: Decision Makers + Verified Emails]
    Contacts --> Checkpoint{🛑 Safety Checkpoint}
    Checkpoint -->|y/n confirmation| Brevo[📬 Brevo Service]
    Brevo -->|POST /smtp/email| Sent[Emails Sent]
    Sent --> Report([📊 Final Report])
```

---

## ⚡ Quick Start

### 1. Prerequisites
- **Python 3.12+**
- API keys for: **Apollo.io, Prospeo, Brevo**

### 2. Installation
Clone the repository and set up your virtual environment:
```bash
git clone <repo-url>
cd outreach-pipeline

python -m venv venv
# On Windows: venv\Scripts\activate
# On Mac/Linux: source venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment Variables
Copy the example environment file and add your actual API credentials:
```bash
cp .env.example .env
```
Edit `.env`:
```env
APOLLO_API_KEY=your_apollo_api_key
PROSPEO_API_KEY=your_prospeo_api_key
BREVO_API_KEY=your_brevo_api_key
BREVO_SENDER_EMAIL=you@yourdomain.com
BREVO_SENDER_NAME=Your Name
```

### 4. Running the Pipeline
Execute the main script. The system will prompt you for a starting domain.
```bash
python main.py
```

<details>
<summary><b>View Example Terminal Session</b></summary>

```text
==================================================
  Automated Cold Outreach Pipeline
==================================================

Enter company domain: openai.com

[1/3] Finding similar companies...
[✓] Completed

[2/3] Finding decision makers & emails...
[✓] Completed

[3/3] Preparing outreach...
[✓] Completed

-------------------------------------
  Pipeline Summary
-------------------------------------
  Companies Found : 25
  Contacts Found  : 40
  Verified Emails : 33
-------------------------------------

Send Emails? (y/n): y

Sending emails...

==================================================
  Final Report
==================================================
  Emails Sent  : 31
  Failed       : 2
  Success Rate : 93.9%
==================================================
```

</details>

---

## 📁 Project Structure

```text
outreach-pipeline/
├── main.py                  # CLI entry point + pipeline orchestrator
├── config.py                # Centralised config loaded from .env
├── requirements.txt         # Project dependencies
├── .env.example             # Template for API keys
│
├── services/                # API Integrations
│   ├── apollo_service.py    # Stage 1: company discovery
│   ├── prospeo_service.py   # Stage 2: decision-maker lookup and email retrieval
│   └── brevo_service.py     # Stage 4: transactional email sending
│
├── models/                  # Data Structures
│   ├── company.py           # Company dataclass
│   ├── contact.py           # Contact dataclass
│   └── email_record.py      # Tracking email send results
│
├── templates/               # Email content
│   └── outreach_template.py # Dynamic subject + body generation
│
├── utils/                   # Shared helpers
│   ├── logger.py            # Structured logger (file + console)
│   ├── retry.py             # Exponential backoff decorator
│   ├── validators.py        # Input validation
│   └── helpers.py           # Deduplication logic
│
└── logs/                    # Execution logs
    └── pipeline.log         
```

---

## 🛠️ Technical Details

### API Integrations
| Service | Endpoint | Auth Header | Method |
| :--- | :--- | :--- | :--- |
| **Apollo.io** | `/organizations/search` | `api_key` | `POST` |
| **Prospeo** | `/domain-search` | `X-KEY` | `POST` |
| **Brevo** | `/smtp/email` | `api-key` | `POST` |

### Error Handling & Resiliency
The pipeline follows a **log-and-continue** pattern. No single bad record will crash an entire batch job.
*   **Validation:** Bad inputs are skipped with a warning before API calls.
*   **API Errors:** Caught per-item, logged, and bypassed.
*   **Retries:** All HTTP calls are wrapped with an exponential backoff decorator (`@retry()`) handling `429, 500, 502, 503, 504` errors automatically.

### Deduplication Strategy
Deduplication is fiercely enforced at every stage:
1. Deduplication on `domain` after Apollo.io search.
2. Deduplication on `linkedin_url` after Prospeo search.
3. Final validation checks before dispatching via Brevo.

---

## 🎯 Interview Talking Points

*   **Service Layer Pattern:** Encapsulating APIs in classes means swapping Apollo.io for a competitor requires touching exactly one file. `main.py` is purely an orchestrator.
*   **Dataclasses over Dicts:** Utilizing typed, hashable `dataclasses` makes deduplication a one-liner via sets and vastly improves code readability.
*   **Dependency Injection:** Services receive their API keys at construction time, making the codebase highly testable and trivially mockable.

---

## 🚀 Future Roadmap

1. **Async I/O:** Implement `aiohttp` + `asyncio` for concurrent API calls.
2. **Web UI:** Build a FastAPI backend + React frontend for non-technical users.
3. **Database Persistence:** Write outputs to PostgreSQL for cross-run deduplication and analytics.
4. **Dockerization:** Containerize for consistent deployment and scheduled cron execution.
5. **CLI Flags:** Add `--domain`, `--dry-run`, and `--limit` flags via `argparse`.
6. **A/B Testing:** Multi-template testing with open-rate tracking via Webhook callbacks.

---
<div align="center">
  <i>Built with ❤️ for modern sales automation.</i>
</div>
