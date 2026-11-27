# ResearchPulse
### Research Data Management, Statistical Analysis, and Intelligence Platform

ResearchPulse is a research-oriented data analysis platform designed to support the systematic processing, examination, and interpretation of structured datasets. The platform aims to integrate dataset management, automated data quality assessment, configurable preprocessing, and statistical analysis within a unified application.

The system is being developed to support analytical workflows involving education, socioeconomic indicators, regional development, and other research domains where structured data analysis is required.

## 1. Objectives

The primary objectives of ResearchPulse are to:

- Establish a centralized environment for managing research datasets.
- Automate preliminary data quality assessment and profiling.
- Provide configurable data preprocessing and cleaning operations.
- Implement commonly used statistical methods through accessible interfaces.
- Support reproducible analytical workflows through stored dataset metadata and processing records.
- Reduce reliance on disconnected tools during routine research data analysis.

## 2. Core Functionalities

### 2.1 Dataset Management
- Ingestion of CSV and Excel datasets.
- File validation and structural inspection.
- Storage of dataset metadata in a PostgreSQL database.
- Retrieval of previously uploaded datasets and associated metadata.

### 2.2 Automated Data Profiling
- Identification of dataset dimensions and variable types.
- Assessment of missing observations.
- Detection of duplicate records.
- Calculation of unique-value counts.
- Generation of descriptive summaries for numerical variables.
- Identification of potential outliers using the Interquartile Range (IQR) method.

### 2.3 Data Preprocessing and Cleaning
- Missing-value treatment using mean, median, and mode imputation.
- Removal of incomplete observations.
- Duplicate-record elimination.
- Outlier treatment through capping or removal.
- Preservation of original datasets alongside processed versions.
- Recording of preprocessing configurations and execution summaries.

### 2.4 Statistical Analysis
- Descriptive statistical analysis.
- Pearson, Spearman, and Kendall correlation methods.
- Group-based descriptive comparisons.
- Independent two-sample Welch's t-test.
- Ordinary Least Squares (OLS) linear regression.
- Estimation of regression coefficients, statistical significance, confidence intervals, and model-fit statistics.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Data Manipulation | Pandas, NumPy |
| Statistical Computing | SciPy, Statsmodels |
| Relational Database | PostgreSQL |
| Object-Relational Mapping | SQLAlchemy |
| Data Validation | Pydantic |
| Spreadsheet Processing | OpenPyXL |
| ASGI Server | Uvicorn |

## 4. System Architecture

ResearchPulse follows a modular backend architecture that separates API routing, data processing, statistical operations, and database management.

```text
ResearchPulse/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── datasets.py
│   │   │   └── analytics.py
│   │   │
│   │   ├── services/
│   │   │   ├── ingestion.py
│   │   │   ├── profiling.py
│   │   │   ├── cleaning.py
│   │   │   └── statistics.py
│   │   │
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── schemas.py
│   │
│   └── requirements.txt
│
├── frontend/
│   └── utils/
│
├── data/
│   ├── sample/
│   └── uploads/
│
├── tests/
├── .env
├── .gitignore
└── README.md
```

## 5. Installation and Configuration

### Prerequisites

- Python 3.10 or later
- PostgreSQL
- Git

### 5.1 Repository Setup

```bash
git clone https://github.com/safin2907/ResearchPulse.git
cd ResearchPulse
```

### 5.2 Virtual Environment

Create and activate a Python virtual environment:

```bash
py -3.11 -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5.3 Dependency Installation

```bash
pip install -r backend/requirements.txt
```

### 5.4 Database Configuration

Create the PostgreSQL user and database:

```sql
CREATE USER researchpulse_user WITH PASSWORD 'your_password';
CREATE DATABASE researchpulse OWNER researchpulse_user;
```

### 5.5 Environment Variables

Create a `.env` file in the project root:

```env
APP_NAME=ResearchPulse
APP_ENV=development
DEBUG=True

DATABASE_URL=postgresql+psycopg2://researchpulse_user:your_password@localhost:5432/researchpulse

UPLOAD_DIR=data/uploads
MAX_UPLOAD_SIZE_MB=25
```

Replace the database password with the credentials configured during database initialization.

### 5.6 Application Execution

Start the backend server from the repository root:

```bash
uvicorn app.main:app --reload --app-dir backend
```

The application API will be accessible at:

- **API Base URL:** http://127.0.0.1:8000
- **Interactive API Documentation:** http://127.0.0.1:8000/docs

## 6. API Reference

| Method | Endpoint | Function |
|---|---|---|
| GET | `/` | Retrieve API information |
| GET | `/health` | Application health verification |
| GET | `/health/db` | Database connectivity verification |
| POST | `/datasets/upload` | Upload a research dataset |
| GET | `/datasets/` | Retrieve dataset records |
| GET | `/datasets/{id}` | Retrieve dataset profile |
| POST | `/analytics/{id}/clean` | Execute data cleaning |
| GET | `/analytics/{id}/cleaned` | Retrieve cleaning records |
| GET | `/analytics/{id}/descriptive` | Generate descriptive statistics |
| GET | `/analytics/{id}/correlation` | Perform correlation analysis |
| GET | `/analytics/{id}/group-comparison` | Generate group comparisons |
| GET | `/analytics/{id}/t-test` | Perform an independent samples t-test |
| POST | `/analytics/{id}/regression` | Execute linear regression |
| GET | `/analytics/cleaned/{id}/download` | Download a processed dataset |

## 7. Analytical Workflow

A typical ResearchPulse workflow consists of the following stages:

1. **Dataset Ingestion:** Import a structured dataset through the API.
2. **Data Assessment:** Examine variable types, missing observations, duplicate records, and potential outliers.
3. **Preprocessing:** Apply selected cleaning strategies while retaining the original dataset.
4. **Statistical Examination:** Conduct descriptive, comparative, and inferential statistical analyses.
5. **Model Estimation:** Apply regression methods to investigate relationships among numerical variables.
6. **Output Retrieval:** Access processed datasets and analytical results through the API.

## 8. Development Roadmap

The project is being developed incrementally. The following roadmap identifies implemented backend functionality and planned extensions.

**Implemented**
- [x] Backend API initialization
- [x] PostgreSQL integration
- [x] CSV and Excel dataset ingestion
- [x] Automated dataset profiling
- [x] Configurable data cleaning
- [x] Descriptive statistical analysis
- [x] Correlation analysis
- [x] Group-based statistical comparison
- [x] Independent samples Welch's t-test
- [x] OLS linear regression

**Planned**
- [ ] Interactive Streamlit frontend
- [ ] Plotly-based data visualization
- [ ] Analytical report generation and export
- [ ] Dataset query and exploration interface
- [ ] Research project and analysis history management
- [ ] Cloud deployment

## 9. Project Status

**Development Stage: Active Development**

The current development phase focuses on backend functionality, including dataset ingestion, automated profiling, preprocessing, and statistical analysis. Frontend integration, visualization, reporting, and deployment are planned for subsequent development phases.

## 10. License

The project is currently under development. Licensing information will be provided in a future release.
