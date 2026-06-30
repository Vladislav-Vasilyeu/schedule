from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from database.connection import Base

class Faculty(Base):
    __tablename__ = "faculties"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    groups = relationship("Group", back_populates="faculty")

class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("faculties.id"), nullable=False)
    course = Column(Integer, nullable=False)
    group_number = Column(String, nullable=False)

    __table_args__ = (
        UniqueConstraint('faculty_id', 'course', 'group_number', name='uq_group'),
    )

    faculty = relationship("Faculty", back_populates="groups")
    lessons = relationship("Schedule", back_populates="group")

class User(Base):
    __tablename__ = "users"
    telegram_id = Column(Integer, primary_key=True, index=True, autoincrement=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=True)
    subgroup = Column(Integer, default=0)
    notification_time = Column(String, nullable=True)

class Schedule(Base):
    __tablename__ = "schedule"
    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)
    time_slot = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    teacher = Column(String, nullable=True)
    classroom = Column(String, nullable=True)
    week_type = Column(Integer, default=0, nullable=False)
    subgroup = Column(Integer, default=0, nullable=False)

    group = relationship("Group", back_populates="lessons")