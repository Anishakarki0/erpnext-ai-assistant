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
- Approved natural-language demonstration questions
- Local analysis of private CSV and ERPNext datasets
- Explicit data source configuration
- Multi-layer external AI privacy enforcement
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
    A[Synthetic Demo Data] --> D[Data Source Selection]
    B[Private CSV] --> D
    C[ERPNext REST API] --> R[Read-only Connector]
    R --> D
    D --> V[Financial and Scope Validation]
    V --> E[Unified Analytics Engine]
    E --> F[Sales Analysis]
    E --> G[Customer Analysis]
    E --> H[Business Health]
    E --> I[Local Summary Provider]

    J[Approved Demo Question] --> K[Privacy Policy]
    L[Internal Synthetic Dataset] --> K
    K --> M[Validated AI Prompt]
    M --> N[Provider Privacy Validation]
    N --> O[Gemini]
    N --> P[OpenAI]
```

Private CSV and ERPNext datasets are processed locally.
External AI requests use a separate synthetic-only workflow.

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
    privacy_policy.py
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

The application uses an internal synthetic dataset by default when no alternative data source is configured.

No API key is required for the mock provider.

```powershell
$env:BUSINESS_DATA_SOURCE = "demo"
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
| Top Customer | Customer A |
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
$env:BUSINESS_DATA_SOURCE = "demo"
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "Gemini API key" -AsSecureString)).Password
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
$env:AI_PROVIDER = "gemini"
.\.venv\Scripts\python.exe assistant.py
```

### OpenAI

```powershell
$env:BUSINESS_DATA_SOURCE = "demo"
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
$env:BUSINESS_DATA_SOURCE = "csv"
$env:AI_PROVIDER = "mock"
$env:SALES_CSV_FILE = "your_local_orders.csv"
.\.venv\Scripts\python.exe assistant.py
```

Private CSV datasets are restricted to local analysis. External AI requests are blocked before prompt construction through the generic business-question workflow.

## Data Source Configuration

| Source | Configuration | Local Analysis | External AI |
|---|---|---|---|
| Synthetic demo | demo | Supported | Approved questions only |
| Private CSV | csv | Supported | Blocked |
| ERPNext | erpnext | Supported | Blocked |

Set `BUSINESS_DATA_SOURCE` explicitly to select a source.

When this variable is absent, the application selects CSV
if `SALES_CSV_FILE` is configured; otherwise it selects demo.

Invalid source configurations are rejected.
Failed ERPNext requests never silently fall back to demo data.

## ERPNext Integration

The application integrates a read-only ERPNext REST API connector
with its unified analytics and reporting engine.

### Implemented capabilities

- HTTPS endpoint validation and token authentication
- Restricted read-only GET requests
- Authentication and permission error handling
- Request timeouts and redirect rejection
- Paginated Sales Order retrieval
- Company, currency and transaction-date filtering
- Submitted Sales Order selection
- Duplicate and response validation
- Financial and dataset consistency validation
- Local sales, customer and business health analysis

### Configuration

Use an authorized ERPNext test environment and a dedicated
API user with minimum required Sales Order read permissions.

```powershell
$env:BUSINESS_DATA_SOURCE = "erpnext"
$env:AI_PROVIDER = "mock"

$env:ERPNEXT_BASE_URL = "https://erp.example.com"
$env:ERPNEXT_API_KEY = Read-Host "ERPNext API key"
$env:ERPNEXT_API_SECRET = [System.Net.NetworkCredential]::new("", (Read-Host "ERPNext API secret" -AsSecureString)).Password

$env:ERPNEXT_COMPANY = "Your Company"
$env:ERPNEXT_CURRENCY = "NPR"
$env:ERPNEXT_FROM_DATE = "2026-12-01"
$env:ERPNEXT_TO_DATE = "2026-12-31"

.\.venv\Scripts\python.exe assistant.py
```

Replace the example configuration with authorized test-site settings.
Never commit real credentials or confidential business records.

The connector and application integration have passed automated
testing using simulated HTTP responses. Live ERPNext validation
remains pending.

## External AI Privacy Architecture

The application deliberately separates private business analytics
from external generative AI demonstrations.

| Protection layer | Responsibility |
|---|---|
| Source selection | Identifies demo, CSV or ERPNext data |
| Application workflow | Blocks external AI for private sources |
| Generic business entry point | Allows local processing only |
| Central privacy policy | Restricts external requests to approved synthetic data and questions |
| Provider validation | Rejects prompts that differ from approved synthetic requests |
| Error handling | Avoids exposing unsupported configuration values |

The external demonstration workflow accepts six approved
business questions instead of unrestricted free-text input.

Private business datasets remain available for deterministic
local analysis without being submitted to external AI providers.

These are application-level safeguards, not a complete
security sandbox or a guarantee of regulatory compliance.

## Automated Testing

Run the complete regression suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Latest verified results

**26 December 2026: 258/258 automated tests passed.**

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
| Central privacy policy tests | 20 |
| Provider privacy tests | 16 |
| Application workflow tests | 20 |
| ERPNext integration tests | 25 |
| Privacy boundary tests | 6 |
| **Total** | **258/258** |

The complete suite passed in 2.353 seconds in the recorded
local development environment.

Additional verification:

- Eight configuration edge-case checks passed separately.
- Dependency compatibility check passed.
- Python syntax validation passed.
- Git diff validation passed.

External provider and ERPNext HTTP tests use simulated responses.
Automated test success does not establish live-service availability,
production readiness or complete security coverage.

## Financial Accuracy and Data Privacy

- Financial calculations use Decimal internally.
- Invalid, negative and non-finite amounts are rejected.
- Duplicate Sales Orders are rejected.
- Mixed companies and currencies are rejected in scoped datasets.
- Unknown order statuses are explicitly identified.
- Credentials are configured through environment variables.
- Private datasets and credential files are excluded through Git ignore rules.
- The public repository contains synthetic sample data.
- External AI is restricted to approved synthetic demonstration requests.
- Private CSV and ERPNext analysis remains local.
- Generic business requests cannot initialize external AI providers.

## Current Limitations

- Live ERPNext connectivity has not yet been validated.
- OpenAI live generation remains untested.
- Unscoped CSV datasets cannot establish company or currency consistency.
- Financial outputs currently use JSON-compatible numeric representations.
- CLI monetary display currently uses two decimal places.
- CSV transaction-date validation is not yet implemented.
- Order status rules require validation against live ERPNext behavior.
- Operational attention indicators are not comprehensive financial risk assessments.
- Application-level privacy controls do not guarantee complete system security or AI accuracy.
- Live pagination completeness and ERPNext monetary precision require further validation.
- The application currently provides a command-line interface rather than a production web service.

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
- [x] ERPNext application integration with simulated HTTP testing
- [ ] Live ERPNext connectivity validation
- [x] Enhanced AI privacy controls and boundary tests
- [ ] Live OpenAI validation
- [ ] Interactive web dashboard
- [ ] Inventory and financial intelligence
- [ ] Authentication and role-based access
- [ ] Continuous integration and deployment
- [ ] Production security hardening

## Project Status

Actively under development as an independent software
engineering portfolio project.

The current milestone delivers a tested business analytics
application supporting synthetic data, private CSV datasets
and read-only ERPNext integration.

It includes deterministic financial calculations, unified
reporting, modular AI providers and a synthetic-only
external AI privacy architecture.

The next milestones focus on live integration validation,
an interactive web dashboard and deployment readiness.

## Author

Anisha Karki

Software Developer | ERPNext | Frappe | Python | Backend Development

GitHub: https://github.com/Anishakarki0
