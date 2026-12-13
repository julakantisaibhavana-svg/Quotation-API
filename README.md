
# Quotation API

## Project Overview
Quotation API is a RESTful backend application developed using Python and FastAPI. It allows users to create quotations, manage multiple quotation versions, and accept quotation versions while protecting accepted records from modification or deletion.

## Features
- Create new quotations.
- Retrieve all quotations.
- Retrieve a quotation by ID.
- Maintain multiple versions of a quotation.
- Create new revisions without overwriting previous versions.
- Accept a quotation version.
- Protect accepted versions from modification and deletion.
- Validate input data and handle errors.
- Store quotation data using SQLite.

## Technologies Used
- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Pytest

## Project Structure

```text
Quotation API/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── routes.py
├── tests/
│   └── test_quotes.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

1. Clone the repository:

   git clone https://github.com/julakantisaibhavana-svg/Quotation-API.git

2. Navigate to the project folder:

   cd Quotation-API

3. Create a virtual environment:

   python -m venv venv

4. Activate the environment:

   .\venv\Scripts\activate

5. Install dependencies:

   pip install -r requirements.txt

6. Start the application:

   uvicorn app.main:app --reload

## API Documentation

After starting the server, open:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/quotes/ | Create quotation |
| GET | /api/quotes/ | Get all quotations |
| GET | /api/quotes/{quote_id} | Get quotation by ID |
| GET | /api/quotes/{quote_id}/versions | Get quotation versions |
| POST | /api/quotes/{quote_id}/revise | Create a revision |
| POST | /api/quotes/{quote_id}/versions/{version_number}/accept | Accept a version |
| GET | /health | Check API health |

## Automated Testing

Run the following command:

python -m pytest -v

The project currently has 9 automated tests, all passing.

## Important Business Rule

Once a quotation version is accepted, it cannot be modified or deleted. Any further revision creates a new version, preserving the accepted version.

## Author
Sai Bhavana
