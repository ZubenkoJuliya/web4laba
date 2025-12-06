# task_11_12.py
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

    led_jobs = relationship("Jobs", foreign_keys="Jobs.team_leader", back_populates="leader")
    jobs_as_collaborator = relationship("Jobs", secondary="job_collaborators", back_populates="collaborators_list")


class Jobs(Base):
    __tablename__ = 'jobs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    team_leader = Column(Integer, ForeignKey('users.id'))
    job = Column(String)
    work_size = Column(Integer)
    start_date = Column(DateTime)
    end_date = Column(DateTime, nullable=True)
    is_finished = Column(Boolean, default=False)

    leader = relationship("User", foreign_keys=[team_leader], back_populates="led_jobs")
    collaborators_list = relationship("User", secondary="job_collaborators", back_populates="jobs_as_collaborator")


class Department(Base):
    __tablename__ = 'departments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    chief = Column(Integer, ForeignKey('users.id'))
    members = Column(String)
    email = Column(String)


def check_table_exists(engine, table_name):
    """Проверяет существование таблицы"""
    inspector = inspect(engine)
    return inspector.has_table(table_name)


def create_department_table_if_not_exists(engine):
    """Создает таблицу departments если она не существует"""
    if not check_table_exists(engine, 'departments'):
        Department.__table__.create(engine)
        print("Таблица 'departments' создана.")
        return True
    return False


def main():
    db_name = input("Введите имя базы данных (например: mars_explorer.db): ")

    try:
        engine = create_engine(f'sqlite:///{db_name}')

        # Проверяем существование таблиц
        required_tables = ['users', 'jobs', 'job_collaborators']
        for table in required_tables:
            if not check_table_exists(engine, table):
                print(f"Ошибка: Таблица '{table}' не найдена в базе данных!")
                return

        # Создаем таблицу departments если ее нет
        is_new = create_department_table_if_not_exists(engine)

        Session = sessionmaker(bind=engine)
        session = Session()

        # Если таблица только что создана, добавляем тестовый департамент
        if is_new:
            # Создаем департамент геологической разведки
            dept = Department(
                title='Геологическая разведка',
                chief=1,  # капитан
                members='1,2,6,7',  # участники
                email='geology@mars.org'
            )
            session.add(dept)
            session.commit()
            print("✅ Добавлен тестовый департамент 'Геологическая разведка'")

        # Часть 1: Показать все департаменты
        departments = session.query(Department).all()

        print("\n" + "=" * 60)
        print("СПИСОК ДЕПАРТАМЕНТОВ")
        print("=" * 60)

        if not departments:
            print("Департаменты не найдены.")
        else:
            for dept in departments:
                print(f"\nДепартамент ID: {dept.id}")
                print(f"  Название: {dept.title}")
                print(f"  Email: {dept.email}")

                # Начальник
                chief_user = session.query(User).get(dept.chief)
                if chief_user:
                    print(f"  Начальник: {chief_user.surname} {chief_user.name} (ID: {chief_user.id})")
                else:
                    print(f"  Начальник: ID {dept.chief} (не найден)")

                # Участники
                member_ids = [int(id_str.strip()) for id_str in dept.members.split(',') if id_str.strip()]
                print(f"  Участники (ID): {', '.join(map(str, member_ids))}")

                # Показываем имена участников
                print(f"  Участники (имена): ", end="")
                member_names = []
                for member_id in member_ids:
                    member = session.query(User).get(member_id)
                    if member:
                        member_names.append(f"{member.surname} {member.name}")
                print(", ".join(member_names) if member_names else "нет участников")

        # Часть 2: Работники департамента 1 с суммарным количеством часов > 25
        print("\n" + "=" * 80)
        print("РАБОТНИКИ ДЕПАРТАМЕНТА 1 С СУММАРНЫМ КОЛИЧЕСТВОМ ЧАСОВ > 25")
        print("=" * 80)

        dept_1 = session.query(Department).filter_by(id=1).first()

        if not dept_1:
            print("Департамент с ID=1 не найден.")
            session.close()
            return

        # Получаем id участников департамента
        member_ids = [int(id_str.strip()) for id_str in dept_1.members.split(',') if id_str.strip()]

        if not member_ids:
            print("В департаменте нет участников.")
            session.close()
            return

        print(f"Департамент: {dept_1.title}")
        print(f"Начальник: ID {dept_1.chief}")
        print(f"Участники: {', '.join(map(str, member_ids))}")
        print("\nРезультаты анализа рабочего времени:")

        found_any = False
        for member_id in member_ids:
            member = session.query(User).get(member_id)
            if not member:
                print(f"\n⚠️  Участник с ID {member_id} не найден в базе данных")
                continue

            # Часы как тимлид
            led_hours = sum(job.work_size for job in member.led_jobs)

            # Часы как участник
            collab_hours = sum(job.work_size for job in member.jobs_as_collaborator)

            total_hours = led_hours + collab_hours

            print(f"\n{member.surname} {member.name} (ID: {member.id})")
            print(f"  Должность: {member.position}")
            print(f"  Часов как тимлид: {led_hours}")
            print(f"  Часов как участник: {collab_hours}")
            print(f"  Всего часов: {total_hours}")

            if total_hours > 25:
                found_any = True
                print(f"  ✅ Суммарное количество часов > 25")

                # Детализация работ
                if member.led_jobs:
                    print(f"  Работы как тимлид:")
                    for job in member.led_jobs:
                        status = "✓ Завершена" if job.is_finished else "▶ В процессе"
                        print(f"    - {job.job}: {job.work_size} часов ({status})")
            else:
                print(f"  ❌ Суммарное количество часов ≤ 25")

        if not found_any:
            print("\n⚠️  Работников с суммарным количеством часов > 25 не найдено.")
        else:
            print("\n✅ Найдены работники с суммарным количеством часов > 25")

        session.close()

    except Exception as e:
        print(f"Ошибка при работе с базой данных: {e}")


if __name__ == "__main__":
    main()