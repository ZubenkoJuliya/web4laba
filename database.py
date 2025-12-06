# database.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from datetime import datetime

Base = declarative_base()


# Таблица для связи многие-ко-многим
class JobCollaborators(Base):
    __tablename__ = 'job_collaborators'

    job_id = Column(Integer, ForeignKey('jobs.id'), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), primary_key=True)


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    surname = Column(String(100))
    name = Column(String(100))
    age = Column(Integer)
    position = Column(String(100))
    speciality = Column(String(100))
    address = Column(String(100))
    email = Column(String(100), unique=True)
    hashed_password = Column(String(200))
    modified_date = Column(DateTime, default=datetime.now)

    # Связи
    led_jobs = relationship("Jobs", foreign_keys="Jobs.team_leader", back_populates="leader")
    jobs_as_collaborator = relationship("Jobs", secondary="job_collaborators", back_populates="collaborators_list")

    def __repr__(self):
        return f"<Colonist> {self.id} {self.surname} {self.name}"


class Jobs(Base):
    __tablename__ = 'jobs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    team_leader = Column(Integer, ForeignKey('users.id'))
    job = Column(String(500))
    work_size = Column(Integer)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime, nullable=True)
    is_finished = Column(Boolean, default=False)

    # Связи
    leader = relationship("User", foreign_keys=[team_leader], back_populates="led_jobs")
    collaborators_list = relationship("User", secondary="job_collaborators", back_populates="jobs_as_collaborator")

    def __repr__(self):
        return f"<Job> {self.job}"


class Department(Base):
    __tablename__ = 'departments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(100))
    chief = Column(Integer, ForeignKey('users.id'))
    members = Column(String(500))
    email = Column(String(100))


# Создаем движок для работы с базой
engine = create_engine('sqlite:///mars_explorer.db')
Session = sessionmaker(bind=engine)


def get_session():
    """Возвращает сессию для работы с базой данных"""
    return Session()


def db():
    return None