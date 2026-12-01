# Freelance Gig Tracker

A Django web app for freelancers to track their gigs, clients and payments. Each user only sees their own data.

## Features

- Register, login and logout
- Two related models: **Client** and **Gig** (each gig belongs to a client and a user)
- Full CRUD for gigs with class-based views
- Add new clients from the app
- Dashboard with total earned and total unpaid
- Filter gigs by status (Pending, In Progress, Delivered)
- Search gigs by title (case-insensitive)
- Pagination (5 gigs per page) that keeps the search and filter
- Data isolation: other users get a 404 on your gigs
- Bootstrap 5 and django-crispy-forms styling
- 19 automated tests

## Tech stack

- Python, Django 6.1
- SQLite
- Bootstrap 5, crispy-forms, crispy-bootstrap5
- Pillow

## Setup

```bash
git clone https://github.com/mehmetsur-dev/gigtracker.git
cd gigtracker
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser.

On macOS or Linux, activate the virtual environment with `source .venv/bin/activate`.

## Run the tests

```bash
python manage.py test
```

## Project structure

- `config/` - project settings and main URLs
- `gigs/` - Client and Gig models, views, templates, tests
- `users/` - registration, login and logout

## What I learned

- Building a full CRUD app with class-based views
- Restricting data per user with `get_queryset()`
- Aggregation with `Sum` and custom context data
- Search, filtering and pagination working together
- Writing tests with Django's `TestCase`

## Author

Mehmet Sur - [GitHub](https://github.com/mehmetsur-dev)