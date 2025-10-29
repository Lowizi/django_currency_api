Country Currency & Exchange API
See README in repo for setup instructions.

Perfect! You want a single ready-to-paste README.md file with everything included. Here it is:

# Django Currency API

This is a Django project that provides a REST API for countries and currency data.  
It allows you to:

- Refresh country data from the public Rest Countries API.
- Retrieve country details by name.
- Generate a summary image with basic statistics.

## Project Structure

core/          # Django project settings currency/      # Django app containing models, views, serializers manage.py      # Django management commands requirements.txt venv/          # Python virtual environment

## API Endpoints

| Endpoint                        | Method | Description                                      |
|---------------------------------|--------|--------------------------------------------------|
| `/api/countries/refresh/`       | POST   | Refreshes country data from Rest Countries API  |
| `/api/countries/`               | GET    | Lists all countries                              |
| `/api/countries/<name>/`        | GET    | Retrieves a country by name                      |
| `/api/countries/image/`         | GET    | Generates and downloads a summary image         |

## Installation

1. Clone the repository:


git clone <your-repo-url>
cd django_currency_api

2. Create and activate a virtual environment:



python -m venv venv
source venv/bin/activate

3. Install dependencies:



pip install -r requirements.txt

4. Run migrations:



python manage.py migrate

5. Start the server:



python manage.py runserver

Usage

Refresh country data:


curl -X POST http://127.0.0.1:8000/api/countries/refresh/

List countries:


curl http://127.0.0.1:8000/api/countries/

Get country details:


curl http://127.0.0.1:8000/api/countries/Nigeria/

Download summary image:


curl http://127.0.0.1:8000/api/countries/image/ --output summary.png

Notes

SQLite is used as the default database.

Make sure you have an internet connection to fetch country data.

Tested on Termux with Python 3.12 and Django 5.2.

Make sure all endpoints are working before submission.

This project is ready for HNGi9 submission.


