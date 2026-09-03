from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError
from database import engine, get_db
from sqlalchemy.orm import Session
from datetime import time, date
import models, schemas

models.Base.metadata.create_all(bind=engine)

app=FastAPI()

#Add CORS middleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ...existing code...

#====================================================
@app.get("/")
def Home():
    return {"message":"Hospital API is running successfully "}


# =================================================
# ================= PATIENT APIs ===================
# =================================================

@app.post("/patients", response_model= schemas.PatientResponse)
def create_patient(patient: schemas.PatientCreate, db: Session= Depends(get_db)):
    new_patient= models.PATIENT(**patient.model_dump())
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient


@app.get("/patients", response_model=list[schemas.PatientResponse])
def get_patient(db: Session=Depends(get_db)):
    return db.query(models.PATIENT).all()


@app.get("/patients/{patient_id}", response_model= schemas.PatientResponse)
def get_patient_by_id(patient_id: int, db: Session= Depends(get_db)):
    patient=db.query(models.PATIENT).filter(models.PATIENT.id==patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail='patient is not represent in the records')
    return patient


@app.put("/patients/{patient_id}", response_model=schemas.PatientResponse)
def update_patient(patient_id: int, patient: schemas.PatientCreate, db: Session = Depends(get_db)):
    db_patient = db.query(models.PATIENT).filter(models.PATIENT.id == patient_id).first()

    if not db_patient:
        raise HTTPException(status_code=404, detail='patient not found')

    for key, value in patient.model_dump().items():
        setattr(db_patient, key, value)

    db.commit()
    db.refresh(db_patient)

    return db_patient


@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int, db: Session= Depends(get_db)):
    db_patient= db.query(models.PATIENT).filter(models.PATIENT.id== patient_id).first()
    
    if not db_patient:
        raise HTTPException(status_code=404, detail="patient not found")
    
    db.delete(db_patient)
    db.commit()
    
    return {"message": "patient deleted successfully"}


# =================================================
# ================= DOCTOR APIs ===================
# =================================================

@app.post("/doctors", response_model=schemas.DoctorResponse)
def create_doctor(doctor: schemas.DoctorCreate, db: Session= Depends(get_db)):
    new_doctor= models.DOCTOR(**doctor.model_dump())
    db.add(new_doctor)
    db.commit()
    db.refresh(new_doctor)
    
    return new_doctor


@app.get("/doctors", response_model= list[ schemas.DoctorResponse])
def get_all_doctors(db: Session= Depends(get_db)):
    return db.query(models.DOCTOR).all()


@app.get("/doctors/{doctor_id}", response_model=schemas.DoctorResponse)
def get_doctor_by_id(doctor_id: int, db: Session= Depends(get_db)):
    doctor= db.query(models.DOCTOR).filter(models.DOCTOR.id == doctor_id).first()
    
    if not doctor:
        raise HTTPException(status_code=404, detail="doctor not found")
    
    return doctor


@app.put("/doctors/{doctor_id}", response_model= schemas.DoctorResponse)
def update_doctor(doctor_id: int, doctor: schemas.DoctorCreate, db: Session= Depends(get_db)):
    db_doctor= db.query(models.DOCTOR).filter(models.DOCTOR.id == doctor_id).first()
    
    if not db_doctor:
        raise HTTPException(status_code=404, detail='doctor not found')
    
    for key, value in doctor.model_dump().items():
            setattr(db_doctor, key, value)
    
    db.commit()
    db.refresh(db_doctor)
    
    return db_doctor


@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int, db: Session= Depends(get_db)):
    db_doctor= db.query(models.DOCTOR).filter(models.DOCTOR.id == doctor_id).first()
     
    if not db_doctor:
        raise HTTPException(status_code=404, detail=" doctor not found")
    
    db.delete(db_doctor)
    db.commit()
        
    return {"message": "Doctor deleted successfully"}

    
# =================================================
# ================= APPOINTMENT APIs ===================
# =================================================    

@app.post("/appointments", response_model=schemas.AppointmentResponse)
def book_appointment(appointment: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    patient = db.query(models.PATIENT).filter(models.PATIENT.id == appointment.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="patient not found")

    doctor = db.query(models.DOCTOR).filter(models.DOCTOR.id == appointment.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="doctor not found")

    if appointment.appointment_date < date.today():
        raise HTTPException(status_code=400, detail="cannot book for past date")

    existing = db.query(models.APPOINTMENT).filter(
        models.APPOINTMENT.doctor_id == appointment.doctor_id,
        models.APPOINTMENT.appointment_date == appointment.appointment_date,
        models.APPOINTMENT.appointment_time == appointment.appointment_time
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Doctor already booked at this time")

    new_appointment = models.APPOINTMENT(**appointment.model_dump())
    db.add(new_appointment)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This doctor is already booked at the same date and time")
    db.refresh(new_appointment)
    return new_appointment


@app.get("/appointments", response_model=list[schemas.AppointmentResponse])
def get_appointments(db: Session = Depends(get_db)):
    return db.query(models.APPOINTMENT).all()


@app.get("/appointments/{appointment_id}", response_model=schemas.AppointmentResponse)
def get_appointment_by_id(appointment_id: int, db: Session = Depends(get_db)):
    appointment = db.query(models.APPOINTMENT).filter(models.APPOINTMENT.id == appointment_id).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="appointment not found")

    return appointment


@app.put("/appointments/{appointment_id}", response_model=schemas.AppointmentResponse)
def update_appointment(appointment_id: int, appointment: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    db_appointment = db.query(models.APPOINTMENT).filter(models.APPOINTMENT.id == appointment_id).first()

    if not db_appointment:
        raise HTTPException(status_code=404, detail="appointment not found")

    for key, value in appointment.model_dump().items():
        setattr(db_appointment, key, value)

    db.commit()
    db.refresh(db_appointment)

    return db_appointment


@app.delete("/appointments/{appointment_id}")
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    db_appointment = db.query(models.APPOINTMENT).filter(models.APPOINTMENT.id == appointment_id).first()

    if not db_appointment:
        raise HTTPException(status_code=404, detail="appointment not found")

    db.delete(db_appointment)
    db.commit()

    return {"message": "Appointment deleted successfully"}