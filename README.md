# 🏥 Hospital Patient Management System

A full-stack Hospital Management System built using **FastAPI**, **PostgreSQL**, and **Streamlit**. This system allows managing Patients, Doctors, and Appointments through a live dashboard and complete CRUD operations.

---

## 🔗 Live Links

| Component | Link |
|---|---|
| Frontend UI (Streamlit) | [frontend-ui-streamlit.onrender.com](https://frontend-ui-streamlit.onrender.com) |
| Backend API (FastAPI) | [backend-api-0gj3.onrender.com](https://backend-api-0gj3.onrender.com) |
| Database | PostgreSQL (cloud-hosted, managed by Render) |

---

## 🛠 Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy
- **Database:** PostgreSQL (Cloud)
- **Frontend:** Streamlit
- **Deployment:** Render (Backend + Database), Streamlit Cloud (Frontend)
- **Features:** RESTful API with Swagger docs, CORS enabled, full CRUD operations

---

## ⚡ Features

- ✅ **Patient Management** — Add, Update, Delete, View Patients
- ✅ **Doctor Management** — Add, Update, Delete, View Doctors
- ✅ **Appointment Management** — Schedule, Update, Cancel, View Appointments
- ✅ **Dashboard** — Quick overview of total patients, doctors, and appointments
- ✅ **Animations** — Balloons on add, snow on delete
- ✅ **Swagger API Docs** — Interactive `/docs` endpoint for backend testing

---

## 📌 Future Improvements

- Authentication & Role-Based Access
- JWT Security for the API
- Docker deployment for easy setup
- Admin dashboard analytics & charts
- Payment / billing integration
- Multi-user support

---

## 🚀 How to Run Locally

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/Sunkara-saivardhan/hospital-patient-management-system.git
cd hospital-patient-management-system
```

### 2️⃣ Backend Setup
```bash
cd backend
python -m venv env

# Activate the virtual environment
source env/bin/activate      # Linux/Mac
.\env\Scripts\activate        # Windows

pip install -r requirements.txt
uvicorn main:app --reload
```
Open Swagger docs at: **http://127.0.0.1:8000/docs**

### 3️⃣ Frontend Setup
```bash
cd ../frontend
pip install -r requirements.txt
```
Update `API_URL` in `app.py` to point to your local backend:
```python
API_URL = "http://127.0.0.1:8000"
```
Run the Streamlit app:
```bash
streamlit run app.py
```

---

## 💡 Notes

- Make sure the backend is running **before** opening the frontend.
- All CRUD operations are fully functional.
- Live deployment links make it easy to test without a local setup.
- Success animations — balloons on add, snow on delete — for a better user experience.

---

## 📄 License

This project is open-source and free to use.
