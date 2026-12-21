# ERPNext AI Business Assistant

An independent Python project combining business analytics, ERPNext-compatible data processing and configurable AI providers to support operational decision-making.

## Project Overview

The assistant converts Sales Order data into structured business metrics, customer insights and operational recommendations.

The project separates deterministic financial calculations from AI-generated explanations, helping reduce unsupported financial conclusions.

## Implemented Features

- Sales Order analysis and fulfillment monitoring
- Customer purchasing analysis and deterministic rankings
- Highest-value Sales Order identification
- Pending delivery and billing analysis
- Order status classification
- Draft and cancelled order exclusion
- Operational attention indicators
- Decimal-based financial calculations
- Duplicate Sales Order detection
- Company and currency consistency validation
- Reusable CSV loader with ERPNext column aliases
- Unified analytics across all reporting modules
- Natural language business questions
- Mock, Gemini and OpenAI provider architecture
- Read-only ERPNext REST API connector
- Paginated Sales Order retrieval with scope validation
- Interactive command-line interface
- Graceful input and error handling
- Automated regression testing

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and backend development |
| Decimal | Financial calculations |
| Google Gen AI SDK | Gemini integration |
| OpenAI Python SDK | OpenAI provider |
| Requests | ERPNext REST API communication |
| CSV and JSON | Data processing and structured context |
| unittest | Automated testing |
| ERPNext / Frappe | Target ERP platform |
| Git and GitHub | Version control |

## System Architecture

```mermaid
flowchart TD
    A[CSV Dataset] --> B[Reusable Data Loader]
    B --> C[Financial and Scope Validation]
    C --> D[Business Analytics Engine]
    D --> E[Sales Analysis]
    D --> F[Customer Analysis]
    D --> G[Business Health]
    D --> H[AI Prompt Builder]
    H --> I[AI Provider Layer]
    I --> J[Mock Provider]
    I --> K[Gemini Provider]
    I --> L[OpenAI Provider]
    M[ERPNext REST API] --> N[Read-only Connector]
    N -. Planned application integration .-> C
```

## Project Structure

```text
erpnext-ai-assistant/
    assistant.py
    analytics_engine.py
    financial_values.py
    dataset_scope.py
    order_status.py
    data_loader.py
    ai_engine.py
    ai_provider.py
    erpnext_connector.py
    sales_analyzer.py
    customer_analyzer.py
    business_health.py
    sales_data.py
    csv_validator.py
    sample_sales_orders.csv
    requirements.txt
    tests/
    README.md
    .gitignore
```

## Installation

Clone the repository:

```powershell
git clone https://github.com/Anishakarki0/erpnext-ai-assistant.git
cd erpnext-ai-assistant
```

Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Quick Start

The application uses the bundled synthetic dataset by default.

No API key is required for the mock provider.

```powershell
Remove-Item Env:SALES_CSV_FILE -ErrorAction SilentlyContinue
$env:AI_PROVIDER = "mock"
.\.venv\Scripts\python.exe assistant.py
```

## Application Menu

1. Sales Analysis
2. Customer Analysis
3. Business Health
4. Ask AI Business Assistant
5. Exit

## Sample Business Insights

| Metric | Result |
|---|---:|
| Total Sales Orders | 4 |
| Total Order Value | 62,000 |
| Completed Orders | 2 |
| Completed Order Value | 27,000 |
| Pending Delivery Orders | 2 |
| Pending Delivery Order Value | 35,000 |
| Pending Billing Orders | 0 |
| Pending Delivery Rate | 50% |
| Total Customers | 3 |
| Top Customer | Demo Customer A |
| Highest-value Order | DEMO-0002 |
| Highest Order Value | 25,000 |
| Delivery Attention Level | HIGH |

All sample records are synthetic. Company and currency are unspecified.

Order values do not represent recognized revenue, profit or outstanding receivables.

## AI Provider Configuration

| Provider | Validation Status |
|---|---|
| Mock | Automated and functional testing completed |
| Gemini | Live generation previously tested with synthetic data |
| OpenAI | Simulated API testing completed; live validation pending |

### Google Gemini

Use the bundled synthetic dataset for external AI demonstrations.

```powershell
Remove-Item Env:SALES_CSV_FILE -ErrorAction SilentlyContinue
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "Gemini API key" -AsSecureString)).Password
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
$env:AI_PROVIDER = "gemini"
.\.venv\Scripts\python.exe assistant.py
```

### OpenAI

```powershell
Remove-Item Env:SALES_CSV_FILE -ErrorAction SilentlyContinue
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "OpenAI API key" -AsSecureString)).Password
$env:OPENAI_MODEL = Read-Host "OpenAI model"
$env:AI_PROVIDER = "openai"
.\.venv\Scripts\python.exe assistant.py
```

Model availability, quotas and pricing depend on provider configuration.

## Custom CSV Data

Required columns:

- name
- customer
- grand_total
- status

ERPNext-style column aliases are also supported.

Optional company and currency columns must appear together. Scoped datasets must contain a consistent company and currency.

```powershell
$env:AI_PROVIDER = "mock"
$env:SALES_CSV_FILE = "your_local_orders.csv"
.\.venv\Scripts\python.exe assistant.py
```

The main CLI blocks external AI providers when a custom dataset is configured.

## ERPNext Connector

The connector currently supports:

- HTTPS endpoint validation
- Environment-based token authentication
- Read-only GET requests
- Restricted endpoint access
- Authentication and permission error handling
- Request timeouts and redirect rejection
- Paginated Sales Order retrieval
- Company, currency and date-range filtering
- Duplicate and response validation

Connector behavior has been tested using simulated HTTP responses.

Live ERPNext connectivity and integration with the main application remain pending.

## Automated Testing

Run the complete regression suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Latest recorded results:

| Test Suite | Passed |
|---|---:|
| OpenAI and Mock provider tests | 10 |
| Gemini provider tests | 7 |
| ERPNext connector tests | 16 |
| Sales Order retrieval tests | 25 |
| Analytics engine tests | 12 |
| Advanced analytics tests | 15 |
| Financial validation tests | 20 |
| Order status tests | 16 |
| Dataset scope tests | 12 |
| Unified reporting tests | 15 |
| CSV loader tests | 23 |
| Total | 171/171 |

An additional 19 functional checks passed, covering the interactive application, standalone reports, CSV validation, error handling and the CLI privacy restriction.

These functional checks were executed separately from the automated regression suite.

## Financial Accuracy and Data Privacy

- Financial calculations use Decimal internally.
- Invalid, negative and non-finite amounts are rejected.
- Duplicate Sales Orders are rejected.
- Mixed companies and currencies are rejected in scoped datasets.
- Unknown order statuses are explicitly identified.
- Credentials are configured through environment variables.
- Private datasets and credential files are excluded through Git ignore rules.
- The public repository contains synthetic sample data.
- External AI is restricted for custom datasets through the main CLI.

## Current Limitations

- Live ERPNext connectivity has not yet been validated.
- OpenAI live generation remains untested.
- Unscoped CSV datasets cannot establish company or currency consistency.
- Financial outputs currently use JSON-compatible numeric representations.
- CLI monetary display currently uses two decimal places.
- CSV transaction-date validation is not yet implemented.
- Order status rules require validation against live ERPNext behavior.
- Operational attention indicators are not comprehensive financial risk assessments.
- AI instructions and CLI restrictions do not guarantee complete privacy or AI accuracy.

Do not submit confidential business information to external AI providers without appropriate authorization and privacy controls.

## Development Roadmap

- [x] CSV processing and validation
- [x] Deterministic business analytics
- [x] Modular AI provider architecture
- [x] Gemini integration with synthetic data
- [x] Interactive command-line assistant
- [x] Read-only ERPNext connector foundation
- [x] Paginated Sales Order retrieval
- [x] Advanced financial and operational analytics
- [x] Unified reporting architecture
- [x] Extended automated regression testing
- [ ] Live ERPNext integration and validation
- [ ] Enhanced AI privacy controls
- [ ] Live OpenAI validation
- [ ] Interactive web dashboard
- [ ] Inventory and financial intelligence
- [ ] Authentication and role-based access
- [ ] Continuous integration and deployment
- [ ] Production security hardening

## Project Status

Actively under development as an independent software engineering project.

The current milestone delivers a tested CSV-based business analytics application, modular AI integration and a read-only ERPNext connector foundation.

## Author

Anisha Karki

Software Developer | ERPNext | Frappe | Python | Backend Development

GitHub: https://github.com/Anishakarki0
