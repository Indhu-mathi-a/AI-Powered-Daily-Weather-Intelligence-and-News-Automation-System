# AI-Powered Daily Weather Intelligence and News Automation System

A modular Python application that collects a Coimbatore forecast from Open-Meteo, applies deterministic weather rules, reads recent international and Indian stories from configurable RSS feeds, and sends a responsive Gmail briefing. Weather recommendations are rule based. When `GROQ_API_KEY` is configured, Groq rewrites RSS publisher descriptions into concise summaries; on any API or response error, the publisher description is retained.

## 1. Project review

The starting project was a single `app.py` script for a Mawsynram weather and travel report. It mixed configuration, API calls, LLM advice, Gmail delivery, menus and a local scheduler. It contained credential fallbacks in source code, depended on Groq for core weather advice, and had no news functionality, cloud workflow, tests or project documentation. The updated project separates these responsibilities; `app.py` remains a compatibility launcher.

## 2. Architecture and modules

```text
main.py
├── utils/config_loader.py       environment and location configuration
├── services/weather_service.py  Open-Meteo current, daily and hourly forecast
├── intelligence/decision_engine.py deterministic umbrella/evening rain/water rules
├── services/news_service.py    recent RSS stories, publisher descriptions and links
└── services/email_service.py   responsive HTML/plain text briefing and Gmail SMTP

config/schedule.json             local schedule source of truth
update_schedule.py                prints GitHub Actions UTC cron
.github/workflows/...             scheduled and manually dispatched cloud run
tests/                            rule, RSS helper, email and schedule checks
```

Weather service failures are shown as unavailable in the email; no weather numbers are fabricated. News sections independently show unavailable or fewer-than-two notes. RSS items older than seven days and items without a parseable publication date are skipped. Network and delivery failures are logged, and the workflow exits nonzero for configuration or email errors.

### Weather rules

- Umbrella: YES when current weather indicates rain, current precipitation is positive, or the daily maximum rain probability is at least 40%.
- Evening rain: YES when a 17:00–21:00 hourly rain probability reaches 40%; otherwise it checks forecast precipitation. If those hours are absent, the result is UNAVAILABLE.
- Water bottle: YES when current temperature is at least 32°C or apparent temperature is at least 30°C.

These are transparent project thresholds, not official warnings. Change them in `intelligence/decision_engine.py` to match an evaluated requirement.

## 3. Abstract and problem statement

People often switch between weather and news applications to plan their day. This project automates collection of local weather and recent national/international news, applies explicit rules to forecast data, and sends a single daily email. It reduces manual checking while preserving source links and clearly identifying unavailable data.

The problem is fragmented daily information and the lack of a simple personalized briefing that combines practical local weather decisions with current news. The proposed system uses public forecast and RSS sources, a deterministic decision engine, and Gmail SMTP in a modular Python application deployed through GitHub Actions.

## 4. Existing and proposed systems

| Existing approach | Proposed system |
|---|---|
| Check multiple apps manually | One configurable daily email |
| Separate weather and news | Combined forecast and international/Indian RSS stories |
| Advice can be opaque | Explicit thresholds and reason text |
| Local-only script | GitHub Actions schedule and manual dispatch |
| Credentials could be in source | Environment variables locally and GitHub Secrets in CI |
| Failures can omit context | Unavailable sections and actionable logs |

## 5. Design diagrams

### Architecture

```mermaid
flowchart LR
  A[Open-Meteo] --> W[Weather service]
  W --> D[Rule-based decision engine]
  B[International RSS] --> N[News service]
  C[India RSS] --> N
  D --> E[Email renderer]
  N --> E
  E --> G[Gmail SMTP]
  S[GitHub Actions schedule or manual dispatch] --> M[main.py]
  M --> W
  M --> N
```

### Data flow

```mermaid
flowchart TD
  U[Location and feed configuration] --> P[Fetch forecast and RSS]
  P --> V{Valid response?}
  V -->|Forecast valid| R[Apply weather thresholds]
  V -->|Forecast failed| X[Mark weather unavailable]
  P --> Q[Filter recent linked news]
  R --> T[Build HTML and text report]
  X --> T
  Q --> T
  T --> SMTP[Authenticate and send Gmail]
```

### Use case

```mermaid
flowchart LR
  Person((Recipient)) -->|Receives briefing| Briefing[Read daily report]
  Admin((Project maintainer)) -->|Configures secrets, location, feeds| Setup[GitHub repository setup]
  Admin -->|Runs manually| Dispatch[GitHub Actions dispatch]
  Cron[Daily GitHub schedule] --> App[Generate and email briefing]
  Dispatch --> App
  App --> Briefing
```

### Activity

```mermaid
flowchart TD
  A([Start]) --> B[Load configuration]
  B --> C[Fetch weather]
  C --> D{Weather available?}
  D -->|Yes| E[Compute recommendations]
  D -->|No| F[Mark section unavailable]
  E --> G[Fetch both RSS feeds]
  F --> G
  G --> H[Render report]
  H --> I[Send Gmail]
  I --> J{Delivery succeeded?}
  J -->|Yes| K([Success])
  J -->|No| L([Fail workflow with error])
```

### Sequence

```mermaid
sequenceDiagram
  participant A as GitHub Actions
  participant M as main.py
  participant W as Open-Meteo
  participant N as RSS publishers
  participant E as Email service
  participant G as Gmail SMTP
  A->>M: Execute scheduled/manual run
  M->>W: Request current/daily/hourly forecast
  W-->>M: JSON forecast or error
  M->>M: Evaluate explicit rules
  M->>N: Request international and Indian feeds
  N-->>M: RSS entries or unavailable notes
  M->>E: Build HTML and plain text report
  E->>G: Authenticate and send
  G-->>E: Accept or reject
  E-->>A: Exit status
```

## 6. Requirements and installation

- Python 3.10 or newer (workflow uses 3.12).
- Internet access to Open-Meteo, RSS feeds and Gmail SMTP.
- Gmail sender with two-step verification and an app password.
- A GitHub repository for cloud scheduling.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, and `RECIPIENT_EMAIL`. Adjust coordinates, label and RSS endpoints as needed. `.env` is ignored by Git. Do not commit credentials. `.env.example` documents local settings. `NEWS_API_KEY` is unnecessary for the default RSS feeds. `GROQ_API_KEY` is optional and enables Groq summaries. The model only receives publisher headlines and descriptions; publisher text remains the fallback if Groq is unavailable.

## 7. Run locally

```powershell
python main.py --preview  # fetch and display, does not require Gmail credentials
python main.py --now      # send one briefing
```

`python app.py --preview` and `python app.py --now` are also supported. Preview still needs network access to the APIs and feeds.

## 8. Scheduling

`config/schedule.json` is local time, defaulting to 15:58 Asia/Kolkata. GitHub Actions evaluates cron in UTC. For this fixed-offset timezone, the default is `28 10 * * *` (10:28 UTC). GitHub Actions does not read JSON to change a `schedule` trigger; after editing the JSON, run:

```powershell
python update_schedule.py
```

Copy its output to the `cron` field in `.github/workflows/daily-weather-news.yml`, then commit and push both files. The generator uses the configured timezone's offset on a representative date; for regions with daylight saving changes, review the cron seasonally or use UTC as the configuration timezone. A GitHub-hosted workflow can start late under platform load.

## 9. GitHub deployment and secrets

1. Create a GitHub repository and push this project.
2. In **Settings → Secrets and variables → Actions**, create secrets `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, and `RECIPIENT_EMAIL`.
3. Optionally create repository variables `LATITUDE`, `LONGITUDE`, `LOCATION_NAME`, `NEWS_FEED_INTERNATIONAL`, `NEWS_FEED_INDIA`, and `GROQ_MODEL`. Missing location variables use the documented Coimbatore defaults.
4. Enable GitHub Actions and allow the workflow to run.
5. Use **Actions → Daily Weather and News Briefing → Run workflow** for a manual run. The daily run follows the committed cron.
6. Inspect the workflow run log for delivery status. Keep credentials only in GitHub Secrets.

`GROQ_API_KEY` is an optional GitHub Secret. When set, the workflow uses Groq for concise news summaries and falls back to publisher descriptions if the request fails. Never put an API key in source code or commit it.

## 10. Testing and evaluation

Run unit tests with:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests cover threshold decisions, unavailable evening data, RSS text cleanup, report rendering for unavailable data, invalid scheduling and UTC cron conversion. Live API and email tests require network access and configured accounts; they were not performed as part of this implementation.

For project evaluation, record measured values instead of assuming success:

- Weather retrieval success rate = successful valid responses / attempts.
- News retrieval success rate = feeds returning at least one valid recent story / feed attempts.
- Email delivery success rate = accepted SMTP submissions / send attempts.
- Rule correctness = matching recommendations / evaluated cases in a labeled forecast fixture set.
- Workflow reliability = successful workflow runs / total scheduled runs.
- Generation time = report completion timestamp minus run start timestamp.

### Test cases

| Case | Expected behavior |
|---|---|
| Rain probability above threshold | Umbrella YES with measured threshold reason |
| No rain and low temperatures | Umbrella NO |
| Evening series missing | Evening recommendation UNAVAILABLE |
| RSS feed fails | News section clearly unavailable; weather still included |
| Weather API fails | Weather marked unavailable; no false measurements |
| Gmail rejects login | Clear authentication error and failed process status |
| Invalid schedule time/zone | Schedule helper raises a configuration error |
| Manual workflow dispatch | Same report path as scheduled execution |

## 11. Demonstration procedure

1. Show the architecture and rule thresholds.
2. Configure `.env` and run `python main.py --preview`.
3. Show a report with both recommendations and linked stories.
4. Temporarily configure an invalid feed to demonstrate the unavailable-news message.
5. Push the project, configure GitHub Secrets and show a manual workflow run.
6. Show the received email and the Actions log.
7. Explain that automated schedule execution depends on GitHub Actions availability and that news availability depends on publisher feeds.

## 12. Limitations and future work

When Groq is configured, news descriptions are rewritten as short summaries; otherwise the RSS publisher description is used. Some feeds omit descriptions or publication dates, and old undated items are skipped. Feed coverage is limited to the configured publishers. Weather thresholds are transparent heuristics and should be evaluated for the selected locale. Gmail SMTP delivery can be delayed or rejected. Future work could add multiple news providers, multilingual content, user profiles, a persisted delivery idempotency key, measured forecast evaluation, and optional fact-constrained LLM summarization with a non-AI fallback.
#   A I - P o w e r e d - D a i l y - W e a t h e r - I n t e l l i g e n c e - a n d - N e w s - A u t o m a t i o n - S y s t e m  
 