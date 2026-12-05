
# Personal Finance Tracker

A RESTful API built with Python and FastAPI to help users manage their personal finances by tracking income and expenses.

Developed by **Makena Dev Studio**.

## Features

- Create financial transactions
- Retrieve all transactions
- Retrieve individual transactions
- Update existing transactions
- Delete transactions
- Calculate total income
- Calculate total expenses
- Calculate account balance
- Validate transaction data
- Automated tests with pytest
- SQLite database integration

## Tech Stack

- Python 3
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Pytest
- Uvicorn

## Project Structure

```text
personal-finance-tracker/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
│
├── tests/
│   └── test_main.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/euphoric-m/personal-finance-tracker.git
cd personal-finance-tracker
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows:

```cmd
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the application

```bash
uvicorn app.main:app --reload
```

## API Documentation

Once the application is running, visit:

- API Documentation: http://127.0.0.1:8000/docs
- Alternative Documentation: http://127.0.0.1:8000/redoc
- Health Check: http://127.0.0.1:8000/health

## Running Tests

Run automated tests using:

```bash
python -m pytest -v
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Welcome message |
| GET | /health | Health check |
| POST | /transactions | Create transaction |
| GET | /transactions | List transactions |
| GET | /transactions/{id} | Get transaction |
| PUT | /transactions/{id} | Update transaction |
| DELETE | /transactions/{id} | Delete transaction |
| GET | /summary | Financial summary |

## Future Improvements

- User authentication
- Monthly financial reports
- Transaction filtering and pagination
- Budget management
- Interactive frontend dashboard
- Data visualization

## Author

**Makena Dev Studio**

GitHub: https://github.com/euphoric-m

---

Built with Python and FastAPI.
