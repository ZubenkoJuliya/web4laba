# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_session, User, Jobs, Department
from sqlalchemy import and_, not_, or_, func
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mars-explorer-secret-key'


# Главная страница
@app.route('/')
def index():
    session = get_session()
    try:
        users_count = session.query(User).count()
        jobs_count = session.query(Jobs).count()
        active_jobs = session.query(Jobs).filter_by(is_finished=False).count()
        depts_count = session.query(Department).count()

        # Получаем последние работы
        recent_jobs = session.query(Jobs).order_by(Jobs.start_date.desc()).limit(5).all()

        # Получаем пользователей из модуля 1
        module1_users = session.query(User).filter_by(address='module_1').limit(5).all()

        return render_template('index.html',
                               users_count=users_count,
                               jobs_count=jobs_count,
                               active_jobs=active_jobs,
                               depts_count=depts_count,
                               recent_jobs=recent_jobs,
                               module1_users=module1_users)
    finally:
        session.close()


# Задание 4: Колонисты в модуле 1
@app.route('/task4')
def task4():
    session = get_session()
    try:
        users = session.query(User).filter_by(address='module_1').all()
        return render_template('task4.html', users=users, title="Колонисты в модуле 1")
    finally:
        session.close()


# Задание 5: Колонисты в модуле 1 без engineer
@app.route('/task5')
def task5():
    session = get_session()
    try:
        users = session.query(User).filter(
            and_(
                User.address == 'module_1',
                not_(User.speciality.like('%engineer%')),
                not_(User.position.like('%engineer%'))
            )
        ).all()
        return render_template('task5.html', users=users, title="Колонисты в модуле 1 без engineer")
    finally:
        session.close()


# Задание 6: Несовершеннолетние
@app.route('/task6')
def task6():
    session = get_session()
    try:
        users = session.query(User).filter(User.age < 18).all()
        return render_template('task6.html', users=users, title="Несовершеннолетние колонисты")
    finally:
        session.close()


# Задание 7: Колонисты с chief или middle
@app.route('/task7')
def task7():
    session = get_session()
    try:
        users = session.query(User).filter(
            or_(
                User.position.like('%chief%'),
                User.position.like('%middle%')
            )
        ).all()
        return render_template('task7.html', users=users, title="Колонисты с chief или middle")
    finally:
        session.close()


# Задание 8: Незавершенные работы < 20 часов
@app.route('/task8')
def task8():
    session = get_session()
    try:
        jobs = session.query(Jobs).filter(
            and_(
                Jobs.work_size < 20,
                Jobs.is_finished == False
            )
        ).all()
        users = {user.id: user for user in session.query(User).all()}
        return render_template('task8.html', jobs=jobs, users=users, title="Незавершенные работы < 20 часов")
    finally:
        session.close()


# Все пользователи
@app.route('/users')
def all_users():
    session = get_session()
    try:
        users = session.query(User).order_by(User.surname, User.name).all()
        return render_template('users.html', users=users, title="Все колонисты")
    finally:
        session.close()


# Все работы
@app.route('/jobs')
def all_jobs():
    session = get_session()
    try:
        jobs = session.query(Jobs).all()
        users = {user.id: user for user in session.query(User).all()}
        return render_template('jobs_table.html', jobs=jobs, users=users, title="Все работы")
    finally:
        session.close()


# Работы по статусу
@app.route('/jobs/status/<status>')
def show_jobs_by_status(status):
    session = get_session()
    try:
        if status == 'active':
            jobs = session.query(Jobs).filter_by(is_finished=False).all()
            title = "Активные работы"
        elif status == 'completed':
            jobs = session.query(Jobs).filter_by(is_finished=True).all()
            title = "Завершенные работы"
        else:
            jobs = session.query(Jobs).all()
            title = "Все работы"

        users = {user.id: user for user in session.query(User).all()}
        return render_template('jobs_by_status.html', jobs=jobs, users=users, title=title, status=status)
    finally:
        session.close()


# Все департаменты
@app.route('/departments')
def all_departments():
    session = get_session()
    try:
        departments = session.query(Department).all()
        users = {user.id: user for user in session.query(User).all()}
        return render_template('departments.html', departments=departments, users=users, title="Все департаменты")
    finally:
        session.close()


# Регистрация пользователя
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        session = get_session()
        try:
            # Получаем данные из формы
            surname = request.form.get('surname')
            name = request.form.get('name')
            age = int(request.form.get('age'))
            position = request.form.get('position')
            speciality = request.form.get('speciality')
            address = request.form.get('address')
            email = request.form.get('email')
            password = request.form.get('password')
            password_confirm = request.form.get('password_confirm')

            # Проверяем пароли
            if password != password_confirm:
                flash('Пароли не совпадают!', 'danger')
                return redirect(url_for('register'))

            # Проверяем уникальность email
            if session.query(User).filter_by(email=email).first():
                flash('Пользователь с таким email уже существует!', 'danger')
                return redirect(url_for('register'))

            # Создаем нового пользователя
            new_user = User(
                surname=surname,
                name=name,
                age=age,
                position=position,
                speciality=speciality,
                address=address,
                email=email,
                hashed_password=generate_password_hash(password),
                modified_date=datetime.now()
            )

            session.add(new_user)
            session.commit()
            flash('Регистрация успешна!', 'success')
            return redirect(url_for('index'))

        except ValueError:
            flash('Возраст должен быть числом!', 'danger')
            return redirect(url_for('register'))
        except Exception as e:
            session.rollback()
            flash(f'Ошибка при регистрации: {str(e)}', 'danger')
            return redirect(url_for('register'))
        finally:
            session.close()

    return render_template('register.html')


# Добавление работы
@app.route('/add_job', methods=['GET', 'POST'])
def add_job():
    if request.method == 'POST':
        session = get_session()
        try:
            team_leader = int(request.form.get('team_leader'))
            job_description = request.form.get('job')
            work_size = int(request.form.get('work_size'))
            collaborators = request.form.get('collaborators', '')
            is_finished = 'is_finished' in request.form

            # Проверяем существование тимлида
            if not session.query(User).get(team_leader):
                flash('Тимлид с указанным ID не существует!', 'danger')
                return redirect(url_for('add_job'))

            # Создаем новую работу
            new_job = Jobs(
                team_leader=team_leader,
                job=job_description,
                work_size=work_size,
                is_finished=is_finished,
                start_date=datetime.now()
            )

            session.add(new_job)
            session.flush()  # Получаем ID новой работы

            # Добавляем коллабораторов
            if collaborators:
                collab_ids = [int(id_str.strip()) for id_str in collaborators.split(',') if id_str.strip()]
                for collab_id in collab_ids:
                    user = session.query(User).get(collab_id)
                    if user:
                        # Добавляем связь многие-ко-многим
                        from database import JobCollaborators
                        job_collab = JobCollaborators(job_id=new_job.id, user_id=collab_id)
                        session.add(job_collab)
                    else:
                        flash(f'Пользователь с ID {collab_id} не существует и не будет добавлен в команду', 'warning')

            session.commit()
            flash('Работа успешно добавлена!', 'success')
            return redirect(url_for('all_jobs'))

        except ValueError:
            flash('Некорректные данные! Проверьте введенные значения.', 'danger')
        except Exception as e:
            session.rollback()
            flash(f'Ошибка при добавлении работы: {str(e)}', 'danger')
        finally:
            session.close()

    session = get_session()
    try:
        users = session.query(User).all()
        return render_template('add_job.html', users=users)
    finally:
        session.close()


# Добавление департамента
@app.route('/add_department', methods=['GET', 'POST'])
def add_department():
    if request.method == 'POST':
        session = get_session()
        try:
            title = request.form.get('title')
            chief = int(request.form.get('chief'))
            members = request.form.get('members')
            email = request.form.get('email')

            # Проверяем существование начальника
            if not session.query(User).get(chief):
                flash('Начальник с указанным ID не существует!', 'danger')
                return redirect(url_for('add_department'))

            # Создаем новый департамент
            new_dept = Department(
                title=title,
                chief=chief,
                members=members,
                email=email
            )

            session.add(new_dept)
            session.commit()
            flash('Департамент успешно добавлен!', 'success')
            return redirect(url_for('all_departments'))

        except Exception as e:
            session.rollback()
            flash(f'Ошибка при добавлении департамента: {str(e)}', 'danger')
            return redirect(url_for('add_department'))
        finally:
            session.close()

    session = get_session()
    try:
        users = session.query(User).all()
        return render_template('add_department.html', users=users)
    finally:
        session.close()


# Поиск пользователей
@app.route('/search/users', methods=['GET', 'POST'])
def search_users():
    if request.method == 'POST':
        session = get_session()
        try:
            query = request.form.get('query', '').strip()
            if not query:
                return redirect(url_for('all_users'))

            # Ищем пользователей по различным полям
            users = session.query(User).filter(
                (User.surname.ilike(f'%{query}%')) |
                (User.name.ilike(f'%{query}%')) |
                (User.position.ilike(f'%{query}%')) |
                (User.speciality.ilike(f'%{query}%')) |
                (User.address.ilike(f'%{query}%'))
            ).all()

            return render_template('search_results.html', users=users, query=query)

        except Exception as e:
            flash(f'Ошибка при поиске: {str(e)}', 'danger')
            return redirect(url_for('all_users'))
        finally:
            session.close()

    return render_template('search_users.html')


# Статистика
@app.route('/stats')
def show_stats():
    session = get_session()
    try:
        # Общая статистика
        total_users = session.query(User).count()
        total_jobs = session.query(Jobs).count()
        active_jobs = session.query(Jobs).filter_by(is_finished=False).count()
        completed_jobs = total_jobs - active_jobs

        # Статистика по модулям
        modules = session.query(
            User.address,
            func.count(User.id).label('count')
        ).group_by(User.address).all()

        # Статистика по должностям
        positions = session.query(
            User.position,
            func.count(User.id).label('count')
        ).group_by(User.position).all()

        # Топ тимлидов по количеству работ и общему времени
        top_leaders_data = []
        users_dict = {user.id: user for user in session.query(User).all()}

        for job in session.query(Jobs).all():
            leader_id = job.team_leader
            if leader_id in users_dict:
                # Находим или создаем запись для этого тимлида
                found = False
                for i, (user, job_count, total_hours) in enumerate(top_leaders_data):
                    if user.id == leader_id:
                        top_leaders_data[i] = (user, job_count + 1, total_hours + job.work_size)
                        found = True
                        break

                if not found:
                    top_leaders_data.append((users_dict[leader_id], 1, job.work_size))

        # Сортируем по количеству работ
        top_leaders = sorted(top_leaders_data, key=lambda x: x[1], reverse=True)[:5]

        # Текущее время для отображения
        from datetime import datetime
        current_time = datetime.now().strftime('%d.%m.%Y %H:%M:%S')

        return render_template('stats.html',
                               total_users=total_users,
                               total_jobs=total_jobs,
                               active_jobs=active_jobs,
                               completed_jobs=completed_jobs,
                               modules=modules,
                               positions=positions,
                               top_leaders=top_leaders,
                               current_time=current_time)

    except Exception as e:
        flash(f'Ошибка при загрузке статистики: {str(e)}', 'danger')
        return redirect(url_for('index'))
    finally:
        session.close()


if __name__ == '__main__':
    print("=" * 60)
    print("🌐 Марсианская экспедиция - Веб-приложение")
    print("=" * 60)
    print("📊 Возможности системы:")
    print("  👥 Управление колонистами (регистрация, поиск, фильтрация)")
    print("  🔧 Учет работ (создание, просмотр по статусу, статистика)")
    print("  🏢 Управление департаментами")
    print("  📈 Статистика и аналитика")
    print("  🔍 Расширенный поиск")
    print("=" * 60)
    print("🌐 Запуск сервера: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)