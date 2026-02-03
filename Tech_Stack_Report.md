# Technical Architecture Report: Zepto vs Blinkit Analytics

## 1. Technology Stack
The solution uses a hybrid approach, leveraging **Python** for robust data processing and **Web Technologies** for lightweight, portable visualization.

### Backend (Data Processing & Analysis)
*   **Language**: Python 3.10+
*   **Key Libraries**:
    *   **Pandas (`pandas`)**: The core engine for data cleaning, transformation, and aggregation. Used for handling large CSV datasets, performing joins (merges), and calculating statistical variances.
    *   **NumPy (`numpy`)**: Used for numerical operations and handling empty/NaN values.
    *   **JSON (`json`)**: Native Python library used to serialize the analyzed insights into lightweight data structures for the frontend.
*   **Architecture**: Modular Scripting architecture. Each domain (Pricing, Stock, Promos) has a dedicated `analyze_*.py` script to ensure maintainability.

### Frontend (Visualization & Dashboarding)
*   **Languages**: HTML5, CSS3, JavaScript (ES6+).
*   **Frameworks**: None (Vanilla). The dashboard is built without heavy frameworks like React or Angular to ensure it runs as a single, standalone file that requires no server installation.
*   **Visualization Library**: **Chart.js** (v3+). A lightweight, open-source library used to render the Radar Charts, Bar Graphs, and Pie Charts directly in the browser.
*   **Styling**: Custom CSS Grid and Flexbox for a responsive "Command Center" layout.

### Data Interchange
*   **JSON**: Acts as the "API" layer. Python calculates the metrics and saves them as JSON files (`pricing_metrics.json`, etc.). The HTML dashboard reads these JSON objects to populate the charts.

## 2. Power BI Enablement (Data Export Layer)
*Note: The interactive dashboard currently running is HTML-based. Power BI is supported as a downstream target.*

To allow the team to build enterprise reports on Windows, we built a dedicated **Data Engineering Pipeline**:
*   **ETL Script**: `prepare_powerbi_data.py` (Python)
*   **Function**: Transforms nested JSON hierarchical data into **Relational Tables** (Flat CSVs).
*   **Output**: 10 clean CSV files (Star-Schema compatible) ready for import into Power BI.
*   **Role**: This layer handles the "T" (Transform) in ETL, so Power BI only needs to handle Visualization.

## 3. Data Flow Diagram
```mermaid
graph TD
    A[Raw Data (CSV)] -->|Load & Clean| B(Python / Pandas)
    B -->|Calculate Metrics| C{Analysis Scripts}
    C -->|Export JSON| D[Active Dashboard (HTML/JS)]
    C -->|Export CSV| E[Power BI Ready Datasets]
    E -.->|Import| F[Power BI Desktop (Windows)]
```

## 4. Key Advantages of This Stack
1.  **Zero-Dependency Portability**: The final HTML dashboard runs offline in any Chrome/Edge browser.
2.  **Reproducibility**: The Python pipeline ensures that if the raw data changes, the entire analysis can be re-run in seconds.
3.  **Flexibility**: We support both a quick Web View (HTML) and a Deep Dive View (Power BI).
