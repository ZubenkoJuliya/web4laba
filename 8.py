# task_8.py
from sqlalchemy import create_engine, and_, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship

Base = declarative_base()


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

    def __repr__(self):
        return f"<Job> {self.job}"


def check_table_exists(engine, table_name):
    """Проверяет существование таблицы"""
    inspector = inspect(engine)
    return inspector.has_table(table_name)


def main():
    db_name = input("Введите имя базы данных (например: mars_explorer.db): ")

    try:
        engine = create_engine(f'sqlite:///{db_name}')

        # Проверяем существование таблицы
        if not check_table_exists(engine, 'jobs'):
            print("Ошибка: Таблица 'jobs' не найдена в базе данных!")
            return

        Session = sessionmaker(bind=engine)
        session = Session()

        # Запрос: незавершенные работы менее 20 часов
        jobs = session.query(Jobs).filter(
            and_(
                Jobs.work_size < 20,
                Jobs.is_finished == False
            )
        ).all()

        if not jobs:
            print("Незавершенных работ менее 20 часов не найдено.")
        else:
            print(f"Найдено {len(jobs)} незавершенных работ менее 20 часов:")
            print("=" * 70)
            for job in jobs:
                print(job)
                print(f"  ID работы: {job.id}")
                print(f"  Продолжительность: {job.work_size} часов")
                print(f"  ID тимлида: {job.team_leader}")
                if job.start_date:
                    print(f"  Дата начала: {job.start_date.strftime('%d.%m.%Y %H:%M')}")
                print("-" * 40)

        session.close()

    except Exception as e:
        print(f"Ошибка при работе с базой данных: {e}")


if __name__ == "__main__":
    main()