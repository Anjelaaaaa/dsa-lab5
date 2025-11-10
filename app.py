from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')


# Инициализация расширений
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Создание таблиц
with app.app_context():
    db.create_all()


# 3. Endpoint для корневой страницы
@app.route('/')
def index():
    if current_user.is_authenticated:
        return render_template('index.html')
    else:
        return redirect(url_for('login'))


# 4. Endpoint для страницы входа (GET)
@app.route('/login', methods=['GET'])
def login_form():
    return render_template('login.html')


# 5. Endpoint для авторизации (POST)
@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')
    
    # Проверка обязательных полей
    if not email or not password:
        flash('Все поля обязательны для заполнения', 'error')
        return render_template('login.html')
    
    # Поиск пользователя по email
    user = User.query.filter_by(email=email).first()
    
    if not user:
        flash('Пользователь с таким email не найден', 'error')
        return render_template('login.html')
    
    # Проверка пароля
    if not user.check_password(password):
        flash('Неверный пароль', 'error')
        return render_template('login.html')
    
    # Успешная авторизация
    login_user(user)
    return redirect(url_for('index'))


# 6. Endpoint для страницы регистрации (GET)
@app.route('/signup', methods=['GET'])
def signup_form():
    return render_template('signup.html')


# 7. Endpoint для регистрации (POST)
@app.route('/signup', methods=['POST'])
def signup():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    
    # Проверка обязательных полей
    if not name or not email or not password:
        flash('Все поля обязательны для заполнения', 'error')
        return render_template('signup.html')
    
    # Проверка существования пользователя
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        flash('Пользователь с таким email уже существует', 'error')
        return render_template('signup.html')
    
    # Создание нового пользователя
    new_user = User(name=name, email=email)
    new_user.set_password(password)
    
    db.session.add(new_user)
    db.session.commit()
    
    flash('Регистрация прошла успешно! Теперь вы можете войти.', 'success')
    return redirect(url_for('login'))


# 8. Endpoint для выхода
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)