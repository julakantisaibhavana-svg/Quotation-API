# QUOTATION API – IMPLEMENTATION NOTES

## 1. Project Overview
The Quotation API is a backend application developed using Python and FastAPI. It provides functionality to create quotations, manage multiple quotation versions, and accept quotation versions.

The main objective is to maintain quotation history and ensure that accepted quotation versions cannot be modified or deleted.

## 2. Technologies Used

- **Python 3.11:** Backend programming language.
- **FastAPI:** Framework for developing REST APIs.
- **SQLAlchemy:** ORM used to interact with the database.
- **SQLite:** Database used for persistent storage.
- **Pydantic:** Request validation and response serialization.
- **Pytest:** Automated testing framework.

## 3. Application Architecture

The application is divided into separate modules:

- **main.py:** Initializes the FastAPI application and registers routes.
- **database.py:** Configures the database connection and session management.
- **models.py:** Defines database tables and quotation version protection rules.
- **schemas.py:** Defines request and response validation schemas.
- **routes.py:** Implements quotation API endpoints.
- **test_quotes.py:** Contains automated test cases.

## 4. Database Design

The application uses two database tables.

### Quotes Table

Stores the main quotation information.

Fields:
- id
- customer_name
- service
- created_at

### Quote Versions Table

Stores individual versions of each quotation.

Fields:
- id
- quote_id
- version_number
- amount
- description
- status
- created_at
- accepted_at

A quotation can have multiple versions. Each version is associated with its original quotation through quote_id.

## 5. API Implementation

The following endpoints are implemented:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/quotes/ | Create a quotation |
| GET | /api/quotes/ | Retrieve all quotations |
| GET | /api/quotes/{quote_id} | Retrieve a quotation |
| GET | /api/quotes/{quote_id}/versions | Retrieve quotation versions |
| POST | /api/quotes/{quote_id}/revise | Create a new version |
| POST | /api/quotes/{quote_id}/versions/{version_number}/accept | Accept a quotation version |
| GET | /health | Check API health |

## 6. Version Management

When a new quotation is created, the application generates Version 1 with Draft status.

When a revision is requested:
1. The application identifies the latest version.
2. It calculates the next version number.
3. It creates a new version record.
4. The previous version remains stored.

This approach preserves the complete quotation history.

## 7. Accepted Version Protection

A major business rule is that accepted quotation versions must remain unchanged.

SQLAlchemy event listeners are implemented to prevent:
- Updating an accepted quotation version.
- Deleting an accepted quotation version.

The application checks the previously stored status before allowing an update.

Further revisions are created as separate version records instead of modifying accepted records.

## 8. Validation and Error Handling

Pydantic schemas validate incoming request data.

Examples:
- Customer name must contain at least two characters.
- Service name must contain at least two characters.
- Quotation amount must be greater than zero.

The API also returns HTTP errors for missing quotations and quotation versions.

## 9. Automated Testing

Pytest and FastAPI TestClient are used to test the application.

The project currently includes nine automated tests covering:

1. Creating a quotation.
2. Retrieving all quotations.
3. Retrieving a quotation by ID.
4. Creating a revision.
5. Accepting a quotation version.
6. Preserving an accepted version.
7. Rejecting invalid amounts.
8. Handling quotations that do not exist.
9. Preventing modifications to accepted versions.

**Test Result:** 9 passed, 0 failed.

## 10. Running the Application

Install the dependencies:

pip install -r requirements.txt

Start the server:

uvicorn app.main:app --reload

Open the API documentation:

http://127.0.0.1:8000/docs

Run automated tests:

python -m pytest -v

## 11. Conclusion

The Quotation API successfully implements quotation creation, version management, acceptance, data validation, and accepted-version protection.

Automated testing confirms that all nine implemented test cases pass.

The application demonstrates the use of REST APIs, database integration, ORM-based data management, and automated backend testing.