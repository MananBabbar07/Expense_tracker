# 💸 Ledger — Personal Expense Tracker & Financial Dashboard

A modern, full-stack financial tracking web application built with **Django 6**, **Vanilla CSS**, and **Chart.js**. Ledger provides real-time financial health monitoring, month-over-month trend analytics, custom category management, budget tracking with automated over-budget alerts, and historical reporting.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.0-092E20?style=flat-square&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.style=flat-square)

---

## ✨ Features

- 📊 **Financial Dashboard**: Real-time overview of monthly Income, Expenses, Net Balance, and Savings Rate (`(Income - Expenses) / Income * 100`).
- 📈 **Month-over-Month (MoM) Analytics**: Tracks percentage increases/decreases compared to the previous month.
- 🍩 **Expense Distribution Chart**: Interactive Donut Chart powered by Chart.js displaying category-wise spending breakdown and percentages.
- 🚨 **Smart Budgeting & Alerts**: 
  - Set monthly budget limits per category.
  - Overall progress bar with dynamic over-budget detection.
  - Pulsing red alert styling and budget exceeded badges when spending limits are breached.
- 💚 **Financial Health Sidebar Widget**:
  - Automatically assesses budget compliance.
  - Displays `"You're on track!"` (emerald theme) or `"Attention Needed!"` (crimson red alert theme).
- 🏷️ **Category Management**: Create custom income/expense categories with custom hex colors and Bootstrap icons.
- 💳 **Transaction Tracking**: Filterable transaction list supporting search, category filtering, type filtering (Income/Expense), date range, and pagination.
- 📉 **Monthly & Trend Reports**: Detailed daily spending bar charts, category breakdown, and 6-month historical trend line charts.
- 🔐 **Secure Authentication**: User signup, login (supports Email OR Username), profile avatar support, and session management.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Django 6.0
- **Database**: SQLite3 (Default, easily configurable for PostgreSQL / MySQL)
- **Frontend**: HTML5, Vanilla CSS3 (Custom Design System with CSS variables), Bootstrap Icons
- **Charts**: Chart.js 4.4 (UMD)
- **Date Utilities**: `python-dateutil` for Month-over-Month calculations
- **Testing**: Django `TestCase` test suite

---

## 📁 Project Structure

```text
expense_tracker/
├── accounts/                  # User management & authentication app
│   ├── backends.py            # Email or Username login backend
│   ├── models.py              # Custom User model (avatar, currency)
│   ├── views.py               # Signup, Login, Logout views
│   └── urls.py
├── expenses/                  # Primary financial engine app
│   ├── context_processors.py  # Financial health processor for base.html
│   ├── models.py              # Category, Transaction, and Budget models
│   ├── views.py               # Dashboard & CRUD views
│   ├── utils.py               # Transaction filtering helper
│   ├── tests.py               # Automated test suite
│   └── urls.py
├── reports/                   # Historical analytics & trend reports app
│   ├── views.py               # Monthly report & 6-month trend line logic
│   └── urls.py
├── config/                    # Project configuration
│   ├── settings.py            # Main settings, installed apps, processors
│   └── urls.py                # Primary URL router
├── static/                    # Custom CSS design system & assets
│   └── css/
│       ├── base.css           # Design tokens, typography, CSS variables
│       ├── components/        # Sidebar, dashboard, buttons, tables, forms
├── templates/                 # Modular HTML templates
│   ├── base.html              # Base layout app shell
│   ├── expenses/              # Dashboard, transactions, categories, budgets
│   ├── reports/               # Monthly report template
│   └── accounts/              # Login & Signup templates
├── .env                       # Environment secrets (SECRET_KEY, DEBUG)
├── manage.py                  # Django CLI runner
└── requirements.txt           # Python dependencies
```

---

## 🚀 Quick Start Guide

### Prerequisites

Ensure you have **Python 3.10+** and `pip` installed on your machine.

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/expense_tracker.git
cd expense_tracker
```

### 2. Create and Activate Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-django-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

### 6. Create a Superuser / Admin Account

```bash
python manage.py createsuperuser
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

Open your browser and navigate to **`http://127.0.0.1:8000/`**.

---

## 🧪 Running Automated Tests

Run the Django test suite to verify views, calculations, and database integrity:

```bash
python manage.py test
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
