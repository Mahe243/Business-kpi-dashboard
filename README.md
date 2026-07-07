# 📊 Business KPI Dashboard

An interactive Business KPI Dashboard built with **Streamlit**, **Plotly**, and **TextBlob**.

## Features

- 💰 **Revenue KPI** — total revenue with period-over-period % change
- 📈 **Profit KPI** — total profit, profit margin %
- 👥 **Customer Growth** — new customers per month + cumulative growth chart
- 📆 **Monthly Trends** — revenue & profit trend line chart
- 🔍 **Interactive Filters** — date range, region, category (sidebar)
- 📊 **Plotly Charts** — line, bar, pie, dual-axis charts, all interactive
- 💬 **Customer Feedback Sentiment** — TextBlob-based sentiment analysis (Positive / Neutral / Negative) with polarity score and a live feedback table

---

## Project Structure

```
business_kpi_dashboard/
│
├── app.py                 # Main Streamlit dashboard application
├── generate_data.py       # Script to generate sample sales & feedback data
├── requirements.txt       # Python dependencies
├── README.md               # This file
└── data/
    ├── sales_data.csv      # Sample sales/revenue/profit/customer data (pre-generated)
    └── feedback_data.csv   # Sample customer feedback text data (pre-generated)
```

Sample data is **already included**, so you can run the dashboard immediately.
Regenerate it any time with `python generate_data.py` if you want a fresh random dataset.

---

## Requirements

- Python 3.13 (tested with 3.13.x — your version 3.13.14 works fine)
- pip

---

## Step-by-Step: How to Run in VS Code

### 1. Unzip the project
Unzip `business_kpi_dashboard.zip` and open the folder in VS Code:
```
File → Open Folder → business_kpi_dashboard
```

### 2. Open a terminal in VS Code
`Terminal → New Terminal` (make sure it opens inside the `business_kpi_dashboard` folder).

### 3. Create a virtual environment (recommended)
```bash
python -m venv venv
```

Activate it:

- **Windows (PowerShell):**
  ```bash
  venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

In VS Code, you can also select this environment as your Python interpreter:
`Ctrl+Shift+P → Python: Select Interpreter → venv`

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. (Optional) Regenerate sample data
The repo already ships with `data/sales_data.csv` and `data/feedback_data.csv`,
so this step is optional:
```bash
python generate_data.py
```

### 6. Run the dashboard
```bash
streamlit run app.py
```

### 7. View it in your browser
Streamlit will automatically open your default browser at:
```
http://localhost:8501
```
If it doesn't open automatically, copy that URL into your browser manually.

### 8. Interact with the dashboard
- Use the **sidebar** to filter by date range, region, and category.
- All KPI cards and charts update instantly based on your filters.
- Scroll down to see the **Customer Feedback Sentiment** section powered by TextBlob.

### 9. Stop the app
Go back to the VS Code terminal and press `Ctrl + C`.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| `streamlit: command not found` | Make sure your virtual environment is activated, then re-run `pip install -r requirements.txt` |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` and open `http://localhost:8502` |
| `ModuleNotFoundError: No module named 'textblob'` | Run `pip install textblob` inside your active virtual environment |
| Data files not found error | Run `python generate_data.py` to (re)create the `data/` folder |
| Browser doesn't open automatically | Manually visit `http://localhost:8501` |

---

## Customizing with Your Own Data

Replace `data/sales_data.csv` with your own data, keeping these columns:

| Column | Type | Description |
|---|---|---|
| `Date` | date (YYYY-MM-DD) | Transaction date |
| `Region` | text | Sales region |
| `Category` | text | Product category |
| `Units` | integer | Units sold |
| `Revenue` | float | Revenue for the transaction |
| `Profit` | float | Profit for the transaction |
| `CustomerID` | text | Unique customer identifier |
| `NewCustomer` | boolean (True/False) | Whether this was a first-time customer |

Replace `data/feedback_data.csv` with your own feedback, keeping these columns:

| Column | Type | Description |
|---|---|---|
| `FeedbackID` | integer | Unique ID |
| `Date` | date (YYYY-MM-DD) | Feedback date |
| `Region` | text | Region |
| `Category` | text | Product category |
| `FeedbackText` | text | The customer's feedback/review text |

The app will automatically recompute all KPIs, trends, and sentiment scores from your data — no code changes needed.
