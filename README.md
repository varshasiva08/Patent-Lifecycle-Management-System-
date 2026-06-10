# PatentOS — Patent Lifecycle Management System

A full-stack database application for managing the complete lifecycle of intellectual property patents — from initial filing through expert review, grant, renewals, and expiry.

Built with **MySQL**, **Python**, and **Streamlit**, showcasing advanced database features including triggers, stored procedures, functions, and complex queries.

---

## Tech Stack

| Layer | Technology |
|:------|:-----------|
| Database | MySQL 8.x |
| Backend | Python 3.10+ |
| Web UI | Streamlit |
| DB Connector | mysql-connector-python |
| Data | Pandas |
| Charts | Plotly Express |

---

## Features

### Role-Based Access Control
| Role | Capabilities |
|:-----|:-------------|
| **Admin** | Full dashboard, edit all patents, assign reviewers, update status, manage costs & renewals, audit log, delete records |
| **Inventor** | File new patents, track own portfolio, view review progress, age calculator |
| **Reviewer** | View assigned patents, submit decisions (Approve/Reject/Needs Revision), review history with analytics |
| **Guest/Public** | Public stats & charts, register, file oppositions, run DB feature demos |

### Advanced Database Features
1. **Trigger** — `after_patent_status_update` automatically writes every status change to `Patent_Status_Audit`
2. **Function** — `GetPatentAge(date)` returns decimal patent age via SQL; called live from the UI
3. **Stored Procedure** — `GetPatentsByDomain(domain)` fetches patents by domain with graceful Python fallback
4. **Join Query** — Patents joined with reviewers and decisions
5. **Nested Query** — Reviewers who reviewed Granted patents (double subquery)
6. **Aggregate Query** — Patents with ≥ 2 paid renewals (GROUP BY + HAVING)
---

## Setup

### Prerequisites
- MySQL Server 8.x (XAMPP / standalone)
- Python 3.10+

### 1 — Clone & install
```bash
git clone https://github.com/<your-username>/patent-lifecycle-management
cd patent-lifecycle-management
pip install -r requirements.txt
```

### 2 — Database setup
```bash
mysql -u root -p < patent_system.sql
```

### 3 — Configure credentials
Open `app.py` and update the `get_db_connection()` function:
```python
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_PASSWORD_HERE",   # ← change this
    database="patent_system",
)
```

### 4 — Run
```bash
streamlit run app.py
```

---

## Project Structure

```
patent-lifecycle-management/
├── app.py               # Main Streamlit application
├── patent_system.sql    # Schema, sample data, trigger, function, procedure
├── requirements.txt
└── README.md
```

---

