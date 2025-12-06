# task_9.py
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship

Base = declarative_base()


# Таблица для связи многие-ко-многим
class JobCollaborators(Base):
    __tablename__ = 'job_collaborators'

    job_id = Column(Integer, ForeignKey('jobs.id'), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), primary_key=True)


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    surname = Column(String)
    name = Column(String)
    age = Column(Integer)
    position = Column(String)
    speciality = Column(String)
    address = Column(String)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    modified_date = Column(DateTime)


class Jobs(Base):
    __tablename__ = 'jobs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    team_leader = Column(Integer, ForeignKey('users.id'))
    job = Column(String)
    work_size = Column(Integer)
    start_date = Column(DateTime)
    end_date = Column(DateTime, nullable=True)
    is_finished = Column(Boolean, default=False)

    collaborators = relationship("JobCollaborators")


def check_table_exists(engine, table_name):
    """Проверяет существование таблицы"""
    inspector = inspect(engine)
    return inspector.has_table(table_name)


def main():
    db_name = input("Введите имя базы данных (например: mars_explorer.db): ")

    try:
        engine = create_engine(f'sqlite:///{db_name}')

        # Проверяем существование таблиц
        required_tables = ['jobs', 'job_collaborators', 'users']
        for table in required_tables:
            if not check_table_exists(engine, table):
                print(f"Ошибка: Таблица '{table}' не найдена в базе данных!")
                return

        Session = sessionmaker(bind=engine)
        session = Session()

        # Получаем все работы
        all_jobs = session.query(Jobs).all()

        if not all_jobs:
            print("Работ не найдено.")
            session.close()
            return

        # Считаем количество участников для каждой работы
        jobs_with_collab_count = []
        for job in all_jobs:
            collab_count = session.query(JobCollaborators).filter_by(job_id=job.id).count()
            jobs_with_collab_count.append((job, collab_count))

        # Находим максимальное количество участников
        if jobs_with_collab_count:
            max_count = max(count for _, count in jobs_with_collab_count)
        else:
            max_count = 0

        # Находим работы с максимальным количеством участников
        max_jobs = [job for job, count in jobs_with_collab_count if count == max_count]

        print(f"Наибольший размер команды: {max_count} участников")
        print("=" * 50)

        if len(max_jobs) == 1:
            print("Найдена 1 работа с наибольшей командой:")
        else:
            print(f"Найдено {len(max_jobs)} работ с наибольшей командой:")

        # Выводим тимлидов
        leaders_printed = set()
        for job in max_jobs:
            leader = session.query(User).get(job.team_leader)
            if leader and leader.id not in leaders_printed:
                print(f"{leader.surname} {leader.name}")
                print(f"  ID тимлида: {leader.id}")
                print(f"  Должность: {leader.position}")
                print(f"  Работа: {job.job}")
                print(f"  Количество участников: {max_count}")
                print("-" * 30)
                leaders_printed.add(leader.id)

        session.close()

    except Exception as e:
        print(f"Ошибка при работе с базой данных: {e}")


if __name__ == "__main__":
    main()