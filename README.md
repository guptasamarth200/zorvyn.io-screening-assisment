# Finance Data Processing and Access Control Backend

A RESTful API backend built for a finance dashboard application. This project uses FastAPI, SQLite, and SQLAlchemy. It includes JWT authentication, role-based access control, and a minimal UI to demonstrate functionality without relying on generic external tools like Postman.

Repository: https://github.com/guptasamarth200/zorvyn.io-screening-assisment

## Technologies Used
- Python 3
- FastAPI
- SQLAlchemy 2.0
- SQLite
- Pydantic v2
- bcrypt and python-jose (for secure password hashing and JWT)

## Features
- User roles (Admin, Analyst, Viewer) with distinct permissions.
- Financial record tracking (CRUD operations for income and expenses).
- Dashboard endpoints for aggregated analytics (totals, category breakdowns, monthly trends).
- Native frontend dashboard included to test the API directly from your browser.

## Installation and Setup

1. Clone the repository and navigate into the project directory:
   ```bash
   git clone https://github.com/guptasamarth200/zorvyn.io-screening-assisment.git
   cd zorvyn.io-screening-assisment/finance-backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Seed the database with demo users and sample records:
   ```bash
   python seed.py
   ```
   Demo Accounts Created:
   - Admin: admin@finance.com / admin123
   - Analyst: analyst@finance.com / analyst123
   - Viewer: viewer@finance.com / viewer123

4. Run the application:
   ```bash
   uvicorn main:app --reload
   ```

5. Access the application:
   - Frontend Dashboard (Interactive): http://localhost:8000/
   - API Documentation (Swagger UI): http://localhost:8000/docs

## API Overview
- /auth/: Login and registration for JWT tokens.
- /users/: User management restricted to Admins.
- /records/: Complete CRUD operations for financial records. Analyst and Admin access.
- /dashboard/: Summary analytics and categorized insights.

## Project Structure
- app/: Contains domain models, schemas, routers, and database connection settings.
- static/: Contains HTML, CSS, and JS files for the minimal viewing frontend.
- main.py: FastAPI application entry point.
- seed.py: Script to wipe and populate the database with initial structured data.
