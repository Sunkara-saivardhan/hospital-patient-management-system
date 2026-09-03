from datetime import date, time
from pydantic import BaseModel, ConfigDict


# ------------- patient -------------------
class PatientCreate(BaseModel):
    name: str
    age: int
    gender:str
    email: str
    phone: str
    address: str
    problem: str


class PatientResponse(BaseModel):
    id: int
    name: str
    age: int
    gender:str
    email: str
    phone: str
    address: str
    problem: str

    model_config = ConfigDict(from_attributes=True)


# --------------- doctor ---------------------
class DoctorCreate(BaseModel):
    name: str
    phone: str
    specialization: str


class DoctorResponse(BaseModel):
    id: int
    name: str
    phone: str
    specialization: str

    model_config = ConfigDict(from_attributes=True)


# ---------------- appointment -------------------------
class AppointmentCreate(BaseModel):
    appointment_date: date
    appointment_time: time
    patient_id: int
    doctor_id: int


class AppointmentResponse(BaseModel):
    id: int
    appointment_date: date
    appointment_time: time
    status: str
    patient_id: int
    doctor_id: int

    model_config = ConfigDict(from_attributes=True)