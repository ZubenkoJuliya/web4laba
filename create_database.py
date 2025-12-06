# create_database.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from datetime import datetime
from werkzeug.security import generate_password_hash

Base = declarative_base()


# Таблица для связи многие-ко-многим для collaborators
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

    # Связь с работами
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


def create_database():
    """Создание базы данных и начальных данных"""
    engine = create_engine('sqlite:///mars_explorer.db')
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    # Проверяем, есть ли уже капитан
    captain = session.query(User).filter_by(email='scott_chief@mars.org').first()
    if not captain:
        # Добавляем капитана
        captain = User(
            surname='Scott',
            name='Ridley',
            age=21,
            position='captain',
            speciality='research engineer',
            address='module_1',
            email='scott_chief@mars.org',
            hashed_password=generate_password_hash('captain123')
        )
        session.add(captain)
        session.commit()

        # Добавляем еще колонистов
        colonists = [
            User(surname='Smith', name='John', age=25, position='engineer',
                 speciality='mechanical engineer', address='module_2',
                 email='john.smith@mars.org', hashed_password=generate_password_hash('pass1')),
            User(surname='Johnson', name='Emma', age=19, position='scientist',
                 speciality='biologist', address='module_1',
                 email='emma.j@mars.org', hashed_password=generate_password_hash('pass2')),
            User(surname='Brown', name='Michael', age=32, position='chief engineer',
                 speciality='electrical engineer', address='module_3',
                 email='m.brown@mars.org', hashed_password=generate_password_hash('pass3')),
            User(surname='Davis', name='Sarah', age=17, position='junior scientist',
                 speciality='chemist', address='module_1',
                 email='s.davis@mars.org', hashed_password=generate_password_hash('pass4')),
            User(surname='Wilson', name='David', age=28, position='middle developer',
                 speciality='software engineer', address='module_2',
                 email='d.wilson@mars.org', hashed_password=generate_password_hash('pass5')),
            User(surname='Miller', name='James', age=22, position='geologist',
                 speciality='geological engineer', address='module_1',
                 email='j.miller@mars.org', hashed_password=generate_password_hash('pass6')),
            User(surname='Taylor', name='Lisa', age=30, position='doctor',
                 speciality='medical officer', address='module_3',
                 email='l.taylor@mars.org', hashed_password=generate_password_hash('pass7')),
        ]

        session.add_all(colonists)
        session.commit()

        # Добавляем работу
        job = Jobs(
            team_leader=1,
            job='deployment of residential modules 1 and 2',
            work_size=15,
            start_date=datetime.now(),
            is_finished=False
        )
        session.add(job)
        session.commit()

        # Добавляем еще работы
        jobs_data = [
            Jobs(team_leader=1, job='setup of greenhouse', work_size=10, is_finished=True),
            Jobs(team_leader=3, job='repair of communication system', work_size=8, is_finished=False),
            Jobs(team_leader=2, job='geological survey of area 5', work_size=25, is_finished=False),
            Jobs(team_leader=1, job='maintenance of oxygen generators', work_size=5, is_finished=True),
            Jobs(team_leader=4, job='analysis of soil samples', work_size=12, is_finished=False),
        ]

        session.add_all(jobs_data)
        session.commit()

        # Добавляем коллабораторов
        job_collaborators_data = [
            JobCollaborators(job_id=1, user_id=2),  # Smith для работы 1
            JobCollaborators(job_id=1, user_id=3),  # Johnson для работы 1
            JobCollaborators(job_id=2, user_id=4),  # Davis для работы 2
            JobCollaborators(job_id=2, user_id=5),  # Wilson для работы 2
            JobCollaborators(job_id=3, user_id=1),  # Scott для работы 3
            JobCollaborators(job_id=3, user_id=6),  # Miller для работы 3
            JobCollaborators(job_id=3, user_id=7),  # Taylor для работы 3
            JobCollaborators(job_id=5, user_id=2),  # Smith для работы 5
            JobCollaborators(job_id=5, user_id=3),  # Johnson для работы 5
        ]

        session.add_all(job_collaborators_data)
        session.commit()

        # Создаем департаменты
        departments = [
            Department(
                title='Геологическая разведка',
                chief=1,
                members='1,2,6,7',
                email='geology@mars.org'
            ),
            Department(
                title='Инженерный отдел',
                chief=3,
                members='3,4,5',
                email='engineering@mars.org'
            ),
            Department(
                title='Медицинский отдел',
                chief=8,
                members='8,2',
                email='medical@mars.org'
            )
        ]

        session.add_all(departments)
        session.commit()

    session.close()
    print("База данных создана и заполнена начальными данными!")
    print("Файл: mars_explorer.db")
    print("\nСозданы:")
    print("- Капитан Scott Ridley")
    print("- 7 дополнительных колонистов")
    print("- 6 работ")
    print("- 3 департамента")


if __name__ == "__main__":
    create_database()