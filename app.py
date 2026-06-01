from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
from config import Config
from models import db, Student, Lesson, LessonType, StudentLesson
from forms import RegistrationForm, LoginForm
import random
import string

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
mail = Mail(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return Student.query.get(int(user_id))

def generate_login():
    """Генерирует уникальный логин вида student_XXXXXX"""
    while True:
        login = 'student_' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        if not Student.query.filter_by(login=login).first():
            return login

def generate_password():
    """Генерирует случайный пароль (10 символов)"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=10))

def send_credentials(email, login, password):
    """Отправляет логин и пароль на почту"""
    msg = Message('Данные для входа в расписание',
                  recipients=[email])
    msg.body = f"""Здравствуйте!

Вы зарегистрировались в системе расписания.
Ваши учётные данные:
Логин: {login}
Пароль: {password}

Пожалуйста, сохраните их. Для входа перейдите на сайт.

С уважением,
команда расписания."""
    mail.send(msg)

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        # Проверяем, не занят ли email
        if Student.query.filter_by(email=form.email.data).first():
            flash('Этот email уже зарегистрирован.', 'danger')
            return redirect(url_for('register'))
        # Генерируем логин и пароль
        login = generate_login()
        password = generate_password()
        student = Student(
            email=form.email.data,
            login=login,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            faculty=form.faculty.data,
            group_number=form.group_number.data
        )
        student.set_password(password)
        db.session.add(student)
        db.session.commit()
        # Отправляем письмо
        try:
            send_credentials(form.email.data, login, password)
            flash('Регистрация успешна! Логин и пароль отправлены на вашу почту.', 'success')
        except Exception as e:
            flash(f'Ошибка отправки письма: {e}. Но учётная запись создана. Обратитесь к администратору.', 'warning')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        student = Student.query.filter_by(login=form.login.data).first()
        if student and student.check_password(form.password.data):
            login_user(student)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        flash('Неверный логин или пароль.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Получаем занятия студента с сортировкой по дню недели и времени
    student_lessons = StudentLesson.query.filter_by(student_id=current_user.id).all()
    lessons = [sl.lesson for sl in student_lessons]
    # Группируем по дням для удобства в шаблоне
    days = {i: [] for i in range(1, 8)}
    for lesson in lessons:
        days[lesson.day_of_week].append(lesson)
    # Сортируем занятия внутри дня по времени
    for d in days:
        days[d].sort(key=lambda x: x.start_time)
    return render_template('dashboard.html', days=days, lesson_types=LessonType.query.all())

@app.route('/add_lesson', methods=['GET', 'POST'])
@login_required
def add_lesson():
    if request.method == 'POST':
        lesson_id = request.form.get('lesson_id')
        if lesson_id:
            # Проверка на конфликт времени (необязательно, но добавим)
            new_lesson = Lesson.query.get(lesson_id)
            if new_lesson:
                # Проверяем, нет ли уже такого занятия у студента
                exists = StudentLesson.query.filter_by(student_id=current_user.id, lesson_id=lesson_id).first()
                if exists:
                    flash('Это занятие уже добавлено в ваше расписание.', 'warning')
                else:
                    # Проверка на пересечение по времени в тот же день
                    conflict = False
                    student_lessons = StudentLesson.query.filter_by(student_id=current_user.id).all()
                    for sl in student_lessons:
                        l = sl.lesson
                        if l.day_of_week == new_lesson.day_of_week:
                            if not (l.end_time <= new_lesson.start_time or l.start_time >= new_lesson.end_time):
                                conflict = True
                                break
                    if conflict:
                        flash('Время занятия пересекается с уже добавленным. Измените выбор.', 'danger')
                    else:
                        sl = StudentLesson(student_id=current_user.id, lesson_id=lesson_id)
                        db.session.add(sl)
                        db.session.commit()
                        flash('Занятие добавлено в расписание.', 'success')
            else:
                flash('Занятие не найдено.', 'danger')
        return redirect(url_for('dashboard'))

    # GET: показать список доступных занятий (ещё не добавленных студентом)
    existing_lesson_ids = [sl.lesson_id for sl in StudentLesson.query.filter_by(student_id=current_user.id).all()]
    available_lessons = Lesson.query.filter(~Lesson.id.in_(existing_lesson_ids)).order_by(Lesson.day_of_week, Lesson.start_time).all()
    # Группировка по дням
    days_available = {i: [] for i in range(1, 8)}
    for lesson in available_lessons:
        days_available[lesson.day_of_week].append(lesson)
    return render_template('add_lesson.html', days=days_available, lesson_types=LessonType.query.all())

@app.route('/remove_lesson/<int:lesson_id>', methods=['POST'])
@login_required
def remove_lesson(lesson_id):
    sl = StudentLesson.query.filter_by(student_id=current_user.id, lesson_id=lesson_id).first()
    if sl:
        db.session.delete(sl)
        db.session.commit()
        flash('Занятие удалено из расписания.', 'success')
    else:
        flash('Занятие не найдено.', 'danger')
    return redirect(url_for('dashboard'))

@app.route('/lesson_details/<int:lesson_id>')
@login_required
def lesson_details(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    data = {
        'subject': lesson.subject_name,
        'type': lesson.lesson_type.name if lesson.lesson_type else 'Не указан',
        'teacher': lesson.teacher_name,
        'day': lesson.day_of_week,
        'start': lesson.start_time.strftime('%H:%M'),
        'end': lesson.end_time.strftime('%H:%M'),
        'room': lesson.room_number or 'не указана',
        'building': lesson.building or 'не указан',
        'address': lesson.address or 'не указан',
        'description': lesson.description or ''
    }
    return jsonify(data)

# Инициализация БД (создать таблицы)
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)