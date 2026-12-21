# ERPNext AI Business Assistant

A Python-based AI-powered business analytics assistant that transforms ERPNext-compatible sales data into structured business insights, operational analysis and actionable recommendations.

## Project Overview

This project combines deterministic business analytics with configurable AI providers to help businesses understand sales performance, customer purchasing patterns and delivery risks.

The current implementation supports CSV-based business data, real Gemini AI-generated responses and a modular architecture designed for future ERPNext REST API integration.

## Implemented Features

- Sales order analysis and fulfillment monitoring
- Customer purchasing analysis and rankings
- Business health and pending delivery risk assessment
- CSV data validation and structured business metrics
- Natural language business questions
- Real AI-powered business analysis using Google Gemini
- Configurable Mock, OpenAI and Gemini providers
- Financial accuracy and currency safeguards
- Missing-data and empty-dataset handling
- Interactive command-line interface
- API error handling and environment-based credentials
- Automated provider testing

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and application logic |
| Google Gen AI SDK | Gemini AI integration |
| OpenAI Python SDK | Configurable OpenAI provider |
| CSV and JSON | Data processing and structured AI context |
| unittest | Automated testing |
| Git and GitHub | Version control |
| ERPNext / Frappe | Target ERP integration |

## System Architecture

```mermaid
flowchart TD
    A[Sales Data CSV] --> B[CSV Validation]
    B --> C[Data Processing]
    C --> D[Business Analytics Engine]
    D --> E[AI Prompt Builder]
    S[Financial and Safety Instructions] --> E
    Q[Business Question] --> E
    E --> F[AI Provider Layer]
    F --> G[Mock Provider]
    F --> H[OpenAI Provider]
    F --> I[Gemini Provider]
    G --> J[Business Assistant]
    H --> J
    I --> J
```

## Project Structure

```text
erpnext-ai-assistant/
    assistant.py
    analytics_engine.py
    ai_engine.py
    ai_provider.py
    ai_test.py
    sales_data.py
    csv_validator.py
    sales_analyzer.py
    customer_analyzer.py
    business_health.py
    sample_sales_orders.csv
    requirements.txt
    tests/
        test_ai_provider.py
        test_gemini_provider.py
    README.md
    .gitignore
```

## Installation

Clone the repository:

```powershell
git clone https://github.com/Anishakarki0/erpnext-ai-assistant.git
cd erpnext-ai-assistant
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## AI Provider Configuration

| Provider | Status |
|---|---|
| Mock | Implemented and tested |
| Gemini | Live API integration tested |
| OpenAI | Implemented and tested with simulated API responses |

### Option 1: Mock Provider

No API key is required.

```powershell
$env:AI_PROVIDER = "mock"
$env:SALES_CSV_FILE = "sample_sales_orders.csv"
python assistant.py
```

### Option 2: Google Gemini

Configure a Gemini API key using masked input:

```powershell
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "Gemini API key" -AsSecureString)).Password
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
$env:AI_PROVIDER = "gemini"
$env:SALES_CSV_FILE = "sample_sales_orders.csv"
python assistant.py
```

Model availability, API quotas and pricing depend on the provider and account configuration.

### Option 3: OpenAI

Configure an OpenAI API key and an available model:

```powershell
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "OpenAI API key" -AsSecureString)).Password
$env:OPENAI_MODEL = Read-Host "OpenAI model"
$env:AI_PROVIDER = "openai"
$env:SALES_CSV_FILE = "sample_sales_orders.csv"
python assistant.py
```

The OpenAI provider has passed simulated API tests. Live OpenAI generation has not yet been validated.

## Application Menu

1. Sales Analysis
2. Customer Analysis
3. Business Health
4. Ask AI Business Assistant
5. Exit

## Example Business Questions

- How is my business performing?
- Which customers have the highest order values?
- What is my pending delivery rate?
- Which operational areas require attention?
- Can my net profit be calculated from the available data?

## Sample Business Insights

| Metric | Result |
|---|---:|
| Total Sales Orders | 4 |
| Total Order Value | 62,000 |
| Completed Orders | 2 |
| Completed Order Value | 27,000 |
| Pending Deliveries | 2 |
| Pending Delivery Value | 35,000 |
| Pending Delivery Rate | 50% |
| Customers in Dataset | 3 |
| Top Customer | Demo Customer A |
| Delivery Attention Level | HIGH |

All included sample records are synthetic. Currency is unspecified.

## Financial Accuracy and AI Safety

The AI prompt includes instructions to:

- Avoid fabricating financial figures.
- Avoid assuming unsupported currencies.
- Distinguish sales order value from recognized revenue.
- Distinguish pending deliveries from outstanding payments.
- Identify missing financial information.
- Avoid unsupported historical conclusions.
- Reject requests to fabricate data or claim ERPNext transactions.
- Separate facts, limitations and recommendations.

These safeguards have been evaluated through selected live AI tests. They do not guarantee complete accuracy or resistance to every prompt injection attempt.

## Automated Testing

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

Latest recorded result:

| Test Suite | Passed |
|---|---:|
| AI provider tests | 10 |
| Gemini provider tests | 7 |
| Total | 17/17 |

Automated provider tests use simulated responses and do not require live API credentials.

## Live AI Validation

Gemini has been manually tested for:

- API connectivity and real content generation
- Business metric accuracy
- Missing financial information
- Prompt injection resistance in a selected test
- Empty business datasets
- Currency and financial terminology safeguards

## Security and Data Privacy

- API credentials are configured through environment variables.
- Private CSV files, backups and credential files are excluded through Git ignore rules.
- The public repository includes synthetic sample data.
- External AI providers receive business context when selected.
- Real business data must not be submitted without appropriate authorization and privacy controls.
- The current application does not connect to or modify live ERPNext records.

## Development Roadmap

- [x] CSV data processing and validation
- [x] Business analytics engine
- [x] AI prompt builder
- [x] Modular AI provider architecture
- [x] Mock provider integration
- [x] OpenAI provider implementation
- [x] Real Gemini AI integration
- [x] Interactive command-line assistant
- [x] Automated provider testing
- [x] Financial accuracy and safety instructions
- [ ] Live OpenAI validation
- [ ] Extended automated testing
- [ ] Read-only ERPNext REST API integration
- [ ] Authentication and role-based access control
- [ ] Interactive web dashboard
- [ ] Production security and deployment

## Project Status

Actively under development.

The analytics engine and Gemini AI integration are operational with synthetic CSV data. Live ERPNext connectivity, production security, authentication and a web-based interface remain planned development milestones.

## Author

Anisha Karki

Software Developer | ERPNext | Frappe | Python | Backend Development

GitHub: https://github.com/Anishakarki0
