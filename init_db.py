# init_db.py
from database import Base, engine, get_session
from database import User, Jobs, Department, JobCollaborators
from werkzeug.security import generate_password_hash
from datetime import datetime


def init_database():
    """Инициализация базы данных"""
    # Создаем все таблицы
    Base.metadata.create_all(engine)

    session = get_session()

    try:
        # Проверяем, есть ли уже данные
        if session.query(User).count() == 0:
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

            # Добавляем работы
            jobs_data = [
                Jobs(team_leader=1, job='deployment of residential modules 1 and 2', work_size=15, is_finished=False),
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
                JobCollaborators(job_id=1, user_id=2),
                JobCollaborators(job_id=1, user_id=3),
                JobCollaborators(job_id=2, user_id=4),
                JobCollaborators(job_id=2, user_id=5),
                JobCollaborators(job_id=3, user_id=1),
                JobCollaborators(job_id=3, user_id=6),
                JobCollaborators(job_id=3, user_id=7),
                JobCollaborators(job_id=5, user_id=2),
                JobCollaborators(job_id=5, user_id=3),
            ]

            session.add_all(job_collaborators_data)
            session.commit()

            # Создаем департаменты
            departments = [
                Department(title='Геологическая разведка', chief=1, members='1,2,6,7', email='geology@mars.org'),
                Department(title='Инженерный отдел', chief=3, members='3,4,5', email='engineering@mars.org'),
                Department(title='Медицинский отдел', chief=8, members='8,2', email='medical@mars.org')
            ]

            session.add_all(departments)
            session.commit()

            print("✅ База данных успешно создана и заполнена!")
            print(f"👥 Добавлено пользователей: {session.query(User).count()}")
            print(f"🔧 Добавлено работ: {session.query(Jobs).count()}")
            print(f"🏢 Добавлено департаментов: {session.query(Department).count()}")
        else:
            print("✅ База данных уже существует и содержит данные.")
            print(f"👥 Пользователей в базе: {session.query(User).count()}")
            print(f"🔧 Работ в базе: {session.query(Jobs).count()}")
            print(f"🏢 Департаментов в базе: {session.query(Department).count()}")

    except Exception as e:
        print(f"❌ Ошибка при создании базы данных: {e}")
        session.rollback()
    finally:
        session.close()


if __name__ == "__main__":
    init_database()