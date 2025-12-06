# task_10.py
from sqlalchemy import create_engine, and_, inspect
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

        # Находим колонистов для изменения
        colonists_to_update = session.query(User).filter(
            and_(
                User.address == 'module_1',
                User.age < 21
            )
        ).all()

        if not colonists_to_update:
            print("Колонистов для изменения адреса не найдено.")
            session.close()
            return

        print(f"Найдено {len(colonists_to_update)} колонистов для изменения адреса:")
        print("=" * 60)

        # Показываем текущие данные
        for colonist in colonists_to_update:
            print(f"ID: {colonist.id}")
            print(f"  ФИО: {colonist.surname} {colonist.name}")
            print(f"  Возраст: {colonist.age} лет")
            print(f"  Текущий адрес: {colonist.address}")
            print(f"  Новый адрес: module_3")
            print("-" * 30)

        # Подтверждение
        confirm = input("\nВы уверены, что хотите изменить адрес этих колонистов? (да/нет): ")

        if confirm.lower() in ['да', 'yes', 'y']:
            # Обновляем адрес
            for colonist in colonists_to_update:
                colonist.address = 'module_3'

            session.commit()
            print("\n✅ Адреса успешно изменены!")

            # Показываем обновленные данные
            print("\nОбновленные данные:")
            for colonist in colonists_to_update:
                print(f"{colonist.surname} {colonist.name} - теперь проживает в {colonist.address}")
        else:
            print("❌ Изменения отменены.")

        session.close()

    except Exception as e:
        print(f"Ошибка при работе с базой данных: {e}")


if __name__ == "__main__":
    main()