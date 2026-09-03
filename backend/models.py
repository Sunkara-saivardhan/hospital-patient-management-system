from sqlalchemy import Column, String, Integer, Date, Time, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base


class PATIENT(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    gender=Column(String)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)
    address = Column(String)
    problem = Column(String)

    appointments = relationship("APPOINTMENT", back_populates="patient", cascade="all, delete-orphan")


class DOCTOR(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, unique=True, index=True)
    specialization = Column(String)

    appointments = relationship("APPOINTMENT", back_populates="doctor", cascade="all, delete-orphan")


class APPOINTMENT(Base):
    __tablename__ = "appointments"
    __table_args__ = (
        UniqueConstraint("doctor_id", "appointment_date", "appointment_time", name="uq_doctor_time_slot"),
    )

    id = Column(Integer, primary_key=True, index=True)
    appointment_date = Column(Date)
    appointment_time = Column(Time)
    status = Column(String, default="booked")

    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"))
    doctor_id = Column(Integer, ForeignKey("doctors.id", ondelete="CASCADE"))

    patient = relationship("PATIENT", back_populates="appointments")
    doctor = relationship("DOCTOR", back_populates="appointments")