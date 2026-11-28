# ERPNext AI Business Assistant

A Python-based business analytics assistant designed to transform ERPNext sales data into structured business insights and support future AI-powered decision-making.

## Project Overview

This project explores the integration of artificial intelligence with ERP systems to help businesses understand sales performance, customer purchasing patterns and delivery risks.

The current implementation uses CSV-based data and a modular AI-ready architecture.

## Implemented Features

- Sales order analysis
- Customer purchasing analysis and rankings
- Business health monitoring
- Pending delivery risk assessment
- CSV data validation
- Structured business metrics
- AI prompt generation
- Configurable AI provider architecture
- Interactive command-line interface
- Input validation and error handling

## Technology Stack

- Python
- CSV and JSON
- OpenAI Python SDK
- Git and GitHub
- ERPNext-compatible sales data structure

## System Architecture

```mermaid
flowchart TD
    A[Sales Data CSV] --> B[CSV Validation]
    B --> C[Data Processing]
    C --> D[Analytics Engine]
    D --> E[AI Prompt Builder]
    E --> F[AI Provider Layer]
    F --> G[Mock Provider]
    G --> H[Business Assistant]
```

## Installation

Clone the repository and navigate to the project directory.

Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the Application

Use the included synthetic sample dataset:

```powershell
$env:SALES_CSV_FILE = "sample_sales_orders.csv"
$env:AI_PROVIDER = "mock"
python assistant.py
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
| Pending Deliveries | 2 |
| Pending Delivery Value | 35,000 |
| Completed Order Value | 27,000 |
| Pending Delivery Rate | 50% |

All included sample records are synthetic.

## Testing

The application has been manually tested for:

- Normal and empty business datasets
- Invalid CSV data
- Missing required CSV columns
- Empty business questions
- Unsupported AI providers
- Menu navigation
- Existing functionality regression
- Application exit

## Development Roadmap

- [x] CSV data processing
- [x] Business analytics engine
- [x] AI prompt builder
- [x] Mock AI provider integration
- [x] Interactive assistant interface
- [ ] Real AI model integration
- [ ] Live ERPNext REST API integration
- [ ] Automated testing
- [ ] Authentication and access control
- [ ] Interactive web dashboard
- [ ] Production deployment

## Project Status

Actively under development.

The current AI provider returns deterministic mock responses for architecture testing. Real AI-generated responses and live ERPNext connectivity are planned for future development.

## Author

Anisha Karki

Software Developer | ERPNext | Frappe | Python | Backend Development

GitHub: https://github.com/Anishakarki0
