from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Task, Category
from datetime import datetime
import weather

auth_bp = Blueprint('auth', __name__)
main_bp = Blueprint('main', __name__)
task_bp = Blueprint('task', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Tên đăng nhập hoặc mật khẩu không đúng.', 'danger')
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user_exists = User.query.filter_by(username=username).first()
        if user_exists:
            flash('Tên đăng nhập đã tồn tại.', 'danger')
        else:
            hashed_password = generate_password_hash(password, method='scrypt')
            new_user = User(username=username, password_hash=hashed_password)
            db.session.add(new_user)
            db.session.commit()
            flash('Đăng ký thành công! Hãy đăng nhập.', 'success')
            return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Cập nhật trạng thái overdue
    now = datetime.now()
    overdue_tasks = Task.query.filter(Task.user_id == current_user.id, Task.deadline < now, Task.status != 'completed').all()
    for t in overdue_tasks:
        t.status = 'overdue'
    db.session.commit()

    all_tasks = Task.query.filter_by(user_id=current_user.id).all()
    total = len(all_tasks)
    completed = len([t for t in all_tasks if t.status == 'completed'])
    in_progress = len([t for t in all_tasks if t.status == 'in_progress'])
    pending = len([t for t in all_tasks if t.status == 'pending'])
    overdue = len([t for t in all_tasks if t.status == 'overdue'])
    
    completion_rate = (completed / total * 100) if total > 0 else 0

    weather_info = weather.get_weather_forecast(all_tasks)

    return render_template('dashboard.html', 
                           total=total, 
                           completed=completed, 
                           in_progress=in_progress, 
                           pending=pending, 
                           overdue=overdue, 
                           completion_rate=round(completion_rate, 1),
                           weather=weather_info)

@task_bp.route('/tasks', methods=['GET'])
@login_required
def list_tasks():
    status = request.args.get('status')
    search = request.args.get('search')
    query = Task.query.filter_by(user_id=current_user.id)
    
    if status:
        query = query.filter_by(status=status)
    if search:
        query = query.filter(Task.title.ilike(f'%{search}%') | Task.description.ilike(f'%{search}%'))
        
    tasks = query.order_by(Task.deadline.asc()).all()
    return render_template('tasks.html', tasks=tasks, current_status=status, current_search=search)

@task_bp.route('/tasks/add', methods=['POST'])
@login_required
def add_task():
    title = request.form.get('title')
    description = request.form.get('description')
    deadline_str = request.form.get('deadline') # format: YYYY-MM-DDTHH:MM
    deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M') if deadline_str else None
    
    new_task = Task(title=title, description=description, deadline=deadline, user_id=current_user.id)
    db.session.add(new_task)
    db.session.commit()
    flash('Thêm công việc thành công.', 'success')
    return redirect(url_for('task.list_tasks'))

@task_bp.route('/tasks/edit/<int:id>', methods=['POST'])
@login_required
def edit_task(id):
    task = Task.query.get_or_404(id)
    if task.user_id != current_user.id:
        return redirect(url_for('task.list_tasks'))
        
    task.title = request.form.get('title')
    task.description = request.form.get('description')
    task.status = request.form.get('status')
    deadline_str = request.form.get('deadline')
    if deadline_str:
        task.deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')
    
    db.session.commit()
    flash('Cập nhật thành công.', 'success')
    return redirect(url_for('task.list_tasks'))

@task_bp.route('/tasks/delete/<int:id>', methods=['POST'])
@login_required
def delete_task(id):
    task = Task.query.get_or_404(id)
    if task.user_id == current_user.id:
        db.session.delete(task)
        db.session.commit()
        flash('Xóa công việc thành công.', 'success')
    return redirect(url_for('task.list_tasks'))

@main_bp.route('/api/chat', methods=['POST'])
@login_required
def chat_ai():
    data = request.json
    user_message = data.get('message', '').lower()
    
    # Lấy task của user
    all_tasks = Task.query.filter_by(user_id=current_user.id).all()
    pending = [t for t in all_tasks if t.status == 'pending']
    in_progress = [t for t in all_tasks if t.status == 'in_progress']
    completed = [t for t in all_tasks if t.status == 'completed']
    overdue = [t for t in all_tasks if t.status == 'overdue']
    
    response_text = ""
    
    if "chưa làm" in user_message or "pending" in user_message:
        if pending:
            response_text = "Bạn có các việc chưa làm là:<br>" + "<br>".join([f"- {t.title}" for t in pending])
        else:
            response_text = "Tuyệt vời, bạn không có việc nào chưa làm!"
            
    elif "đang làm" in user_message or "tiến độ" in user_message:
        if in_progress:
            response_text = "Các việc bạn đang thực hiện:<br>" + "<br>".join([f"- {t.title}" for t in in_progress])
        else:
            response_text = "Hiện tại bạn không có việc nào đang làm dở."
            
    elif "đã làm" in user_message or "hoàn thành" in user_message:
        if completed:
            response_text = "Bạn đã hoàn thành các việc sau, rất xuất sắc:<br>" + "<br>".join([f"- {t.title}" for t in completed])
        else:
            response_text = "Bạn chưa hoàn thành việc nào. Hãy cố lên nhé!"
            
    elif "quá hạn" in user_message:
        if overdue:
            response_text = "Chú ý! Bạn có các việc đã quá hạn:<br>" + "<br>".join([f"- {t.title}" for t in overdue])
        else:
            response_text = "Thật tốt, bạn không có việc nào quá hạn."
            
    else:
        # Tổng hợp
        response_text = f"Chào {current_user.username}! Tổng quan tiến độ của bạn:<br>"
        response_text += f"- Chưa làm: {len(pending)} việc<br>"
        response_text += f"- Đang làm: {len(in_progress)} việc<br>"
        response_text += f"- Hoàn thành: {len(completed)} việc<br>"
        response_text += f"- Quá hạn: {len(overdue)} việc<br>"
        response_text += "<br>Bạn có muốn tôi liệt kê chi tiết trạng thái nào không (ví dụ: 'việc chưa làm')?"
        
    return jsonify({"response": response_text})
