from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'

db = SQLAlchemy(app)

# Database Model
class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, default=False)
    category = db.Column(db.String(50), default='Personal')
    priority = db.Column(db.String(20), default='Medium')
    color = db.Column(db.String(20), default='#667eea')
    order = db.Column(db.Integer, default=0)
    due_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'completed': self.completed,
            'category': self.category,
            'priority': self.priority,
            'color': self.color,
            'order': self.order,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat()
        }

# Category color mapping
CATEGORY_COLORS = {
    'Work': '#ff6b6b',
    'Personal': '#667eea',
    'Shopping': '#48bb78',
    'Health': '#ed8936',
    'Study': '#9f7aea',
    'Other': '#718096'
}

# Routes
@app.route('/')
def index():
    todos = Todo.query.order_by(Todo.order.asc(), Todo.created_at.desc()).all()
    total_tasks = len(todos)
    completed_tasks = len([t for t in todos if t.completed])
    completion_percentage = round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0)
    
    return render_template('index.html', 
                         todos=todos, 
                         categories=CATEGORY_COLORS.keys(),
                         total_tasks=total_tasks,
                         completed_tasks=completed_tasks,
                         completion_percentage=completion_percentage)

@app.route('/add', methods=['POST'])
def add_todo():
    title = request.form.get('title')
    description = request.form.get('description', '')
    category = request.form.get('category', 'Personal')
    priority = request.form.get('priority', 'Medium')
    due_date_str = request.form.get('due_date')
    
    if not title:
        return redirect(url_for('index'))
    
    # Get the highest order number and add 1
    max_order = db.session.query(db.func.max(Todo.order)).scalar() or 0
    
    new_todo = Todo(
        title=title,
        description=description,
        category=category,
        priority=priority,
        color=CATEGORY_COLORS.get(category, '#667eea'),
        order=max_order + 1,
        due_date=datetime.fromisoformat(due_date_str) if due_date_str else None
    )
    
    db.session.add(new_todo)
    db.session.commit()
    
    return redirect(url_for('index'))

@app.route('/toggle/<int:todo_id>')
def toggle_todo(todo_id):
    todo = Todo.query.get_or_404(todo_id)
    todo.completed = not todo.completed
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:todo_id>')
def delete_todo(todo_id):
    todo = Todo.query.get_or_404(todo_id)
    db.session.delete(todo)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/edit/<int:todo_id>', methods=['POST'])
def edit_todo(todo_id):
    todo = Todo.query.get_or_404(todo_id)
    todo.title = request.form.get('title', todo.title)
    todo.description = request.form.get('description', todo.description)
    todo.category = request.form.get('category', todo.category)
    todo.priority = request.form.get('priority', todo.priority)
    todo.color = CATEGORY_COLORS.get(todo.category, '#667eea')
    
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/reorder', methods=['POST'])
def reorder_tasks():
    data = request.get_json()
    task_ids = data.get('task_ids', [])
    
    for index, task_id in enumerate(task_ids):
        todo = Todo.query.get(task_id)
        if todo:
            todo.order = index
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/stats')
def get_stats():
    todos = Todo.query.all()
    total = len(todos)
    completed = len([t for t in todos if t.completed])
    
    # Category breakdown
    category_stats = {}
    for category in CATEGORY_COLORS.keys():
        cat_tasks = [t for t in todos if t.category == category]
        category_stats[category] = {
            'total': len(cat_tasks),
            'completed': len([t for t in cat_tasks if t.completed])
        }
    
    # Priority breakdown
    priority_stats = {}
    for priority in ['High', 'Medium', 'Low']:
        pri_tasks = [t for t in todos if t.priority == priority]
        priority_stats[priority] = len(pri_tasks)
    
    return jsonify({
        'total': total,
        'completed': completed,
        'percentage': round((completed / total * 100) if total > 0 else 0),
        'categories': category_stats,
        'priorities': priority_stats
    })

# Initialize database
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
