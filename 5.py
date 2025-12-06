# task_5.py
from sqlalchemy import create_engine, and_, not_, or_, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, DateTime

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

    def __repr__(self):
        return f"<Colonist> {self.id} {self.surname} {self.name}"


def check_table_exists(engine, table_name):
    """Проверяет существование таблицы"""
    inspector = inspect(engine)
    return inspector.has_table(table_name)


def main():
    db_name = input("Введите имя базы данных (например: mars_explorer.db): ")

    try:
        engine = create_engine(f'sqlite:///{db_name}')

        # Проверяем существование таблицы
        if not check_table_exists(engine, 'users'):
            print("Ошибка: Таблица 'users' не найдена в базе данных!")
            return

        Session = sessionmaker(bind=engine)
        session = Session()

        # Запрос: колонисты в модуле 1, у которых нет 'engineer' в специальности И должности
        colonists = session.query(User).filter(
            and_(
                User.address == 'module_1',
                not_(User.speciality.like('%engineer%')),
                not_(User.position.like('%engineer%'))
            )
        ).all()

        if not colonists:
            print("Колонистов, соответствующих критериям, не найдено.")
        else:
            print(f"Найдено {len(colonists)} колонистов в модуле 1 без 'engineer' в профессии/должности:")
            print("=" * 60)
            for colonist in colonists:
                print(f"ID: {colonist.id}")
                print(f"  ФИО: {colonist.surname} {colonist.name}")
                print(f"  Должность: {colonist.position}")
                print(f"  Профессия: {colonist.speciality}")
                print(f"  Адрес: {colonist.address}")
                print("-" * 30)

        session.close()

    except Exception as e:
        print(f"Ошибка при работе с базой данных: {e}")


if __name__ == "__main__":
    main()