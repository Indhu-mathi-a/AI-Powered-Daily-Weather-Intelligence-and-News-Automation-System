# Project Report: AI-Powered Daily Weather Intelligence and News Automation System

## Abstract

The system automates a daily briefing that combines a local weather forecast with recent international and Indian news. Open-Meteo supplies current, daily and hourly weather data; configurable RSS feeds supply article metadata and publisher-written descriptions. A deterministic decision engine evaluates transparent rain and temperature thresholds and reports recommendations with reasons. A responsive HTML and plain-text report is delivered through Gmail SMTP, and GitHub Actions supports scheduled and manual execution.

## Introduction and problem statement

Daily planning often requires checking multiple sources. This project consolidates weather and news into one personalized message while preserving original links and indicating missing data. The goal is a practical, modular, low-cost automation that avoids invented measurements or news claims.

## Existing system and limitations

The initial implementation was one interactive local Python file focused on travel advice. Weather retrieval, LLM processing, SMTP, settings and scheduling were coupled. It lacked news collection, automated cloud deployment, tests and academic documentation. Credential defaults in source code created security risk, and a Groq key outage blocked weather advice.

## Proposed system and objectives

The proposed application separates services, configuration, decision rules and email rendering. It collects current/high/low weather details, calculates umbrella, evening rain and water-bottle decisions, retrieves two recent stories per configured RSS source, and sends a daily report through Gmail. Objectives include accurate data handling, graceful source failures, configurable location/scheduling, source attribution and measurable evaluation.

## Scope

The default configuration targets Coimbatore, Tamil Nadu. The system supports one recipient, one international feed and one India feed by default. It includes local preview and send modes and GitHub Actions automation. It does not provide emergency alerts, guaranteed forecast accuracy or broad multi-publisher coverage. If a Groq key is configured, the system produces concise summaries from RSS descriptions and falls back to the original description on API errors.

## Literature survey

The design uses provider APIs and RSS as established machine-readable data interfaces. Open-Meteo returns structured forecast data. RSS/Atom feeds distribute publisher headlines, publication metadata, article links and sometimes descriptions. Rule-based decision systems are explainable and reproducible, which is useful for recommendations that should be traceable to measured inputs. SMTP is used for delivery through Gmail. GitHub Actions provides event-driven scheduled and manually triggered workflows. The implementation retains source provenance rather than treating generated language as a source of facts.

## Requirements

### Software

Python 3.10+, `requests`, `feedparser`, optional `python-dotenv`, GitHub Actions, Gmail SMTP, Open-Meteo endpoint, and accessible RSS feeds.

### Hardware

A standard internet-connected computer for local execution; for cloud execution, no dedicated host is required beyond a GitHub hosted runner.

## System design

See the Mermaid architecture, data flow, use case, activity and sequence diagrams in `README.md`. The core flow is: configuration → weather and feed requests → validation/filtering → deterministic decisions → HTML/plain-text report → SMTP delivery. Weather failure produces an unavailable section; news feed failures do not discard the remaining data.

## Module descriptions

- `services/weather_service.py`: Open-Meteo request and response checks.
- `services/news_service.py`: RSS parsing, seven-day filtering, duplicate removal, source and link retention.
- `intelligence/decision_engine.py`: weather condition labels and deterministic YES/NO/UNAVAILABLE results.
- `services/email_service.py`: escaped HTML and plain-text content plus Gmail SMTP handling.
- `utils/config_loader.py`: environment configuration and required email validation.
- `utils/schedule_config.py`: schedule validation and UTC cron generation.
- `main.py`: application orchestration and preview/send CLI.

## API integration and data processing

Weather is requested from Open-Meteo's forecast endpoint with current, daily and hourly fields. Standard usage does not require an API key. International and Indian stories are fetched as RSS XML over HTTPS. Entries missing links or parseable dates, duplicated links, and entries older than seven days are skipped. The publisher description is retained as the fallback summary; an optional Groq chat completion can produce a concise JSON summary using only the title and publisher description. If Groq is not configured or fails, the description remains. The decision engine uses only returned weather fields. SMTP sends a multipart plain-text and HTML message.

## Security and configuration

No keys or passwords are stored in code. Local secrets are loaded from ignored `.env`; cloud credentials use GitHub Secrets. The current application does not require News API credentials. Groq credentials are optional for AI-assisted summaries. Network feed URLs, coordinates, email addresses and model selection are configurable through environment variables and Actions variables.

## Testing strategy

Unit checks cover recommendation thresholds, missing evening forecasts, RSS description cleanup, unavailable-section rendering, invalid schedule configuration and UTC cron generation. Integration checks should exercise live weather feeds and SMTP using dedicated test accounts, but no live integration or email delivery result is claimed here.

## Evaluation criteria

Measure data retrieval success, story availability, SMTP acceptance rate, rule correctness over a labeled fixture set, Actions run success rate, and end-to-end duration. Report actual denominators, collection windows and results after executing the evaluation; no performance result is asserted in this report.

## Deployment and demonstration

Install dependencies, configure local `.env`, preview the report, configure repository secrets, push the schedule workflow, trigger it manually, then verify the Actions status and received message. To change schedule, update `config/schedule.json`, generate the UTC cron with `python update_schedule.py`, update the workflow YAML and push both files.

## Conclusion and future enhancements

The project demonstrates API integration, validation, deterministic decision-making, RSS processing, responsive email and cloud automation. Future enhancements include provider diversity, multiple recipients, delivery deduplication, forecast accuracy measurement, localized rules and more news providers, multilingual content and measured accuracy checks for constrained summarization.
