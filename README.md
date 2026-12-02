# Hospital Patient Management System

A FastAPI and Streamlit application for managing patients, doctors, and appointments.

## Problem

Keep scheduling and record management in one interface with a dashboard for record counts.

## Tech stack

Python, FastAPI, PostgreSQL, SQLAlchemy, Streamlit

## Features

Create, view, update, and delete patients, doctors, and appointments. The API exposes interactive Swagger documentation.

## Approach

SQLAlchemy models persist records in PostgreSQL. Streamlit sends requests to the REST API.

## Run locally

Clone the repository and create a virtual environment.

```bash
git clone https://github.com/Sunkara-saivardhan/hospital-patient-management-system.git
cd hospital-patient-management-system
python -m venv .venv
source .venv/bin/activate
cd backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Set up a PostgreSQL database and configure the connection expected by `backend/database.py` in your local environment. Open `http://127.0.0.1:8000/docs`. In a second terminal, from the repo root, run `cd frontend`, `python -m pip install -r requirements.txt`, and `python -m streamlit run app.py`. For a fully local run, point the local frontend’s `API_URL` at `http://127.0.0.1:8000`. Use synthetic records in demos.

## Project structure

`backend/` holds the API, database layer, and schemas. `frontend/` holds the Streamlit dashboard. Each directory has a dependency manifest.

## Screenshot

<!-- Add a screenshot in docs/ or assets/ and link it here. -->

_Dashboard with synthetic records to be added._
