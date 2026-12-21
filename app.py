from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)


# Task Model
class Task(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    description = db.Column(db.Text, nullable=True)

    completed = db.Column(db.Boolean, default=False)


# Create database
with app.app_context():
    db.create_all()


# Home page - Add and Display Tasks
@app.route('/', methods=['GET', 'POST'])
def index():

    if request.method == 'POST':

        title = request.form['title']
        description = request.form['description']

        new_task = Task(
            title=title,
            description=description
        )

        db.session.add(new_task)
        db.session.commit()

        return redirect(url_for('index'))

    # Task filtering
    status = request.args.get('status', 'all')

    if status == 'pending':

        tasks = Task.query.filter_by(completed=False).all()

    elif status == 'completed':

        tasks = Task.query.filter_by(completed=True).all()

    else:

        tasks = Task.query.all()

    return render_template('index.html', tasks=tasks)


# Delete Task
@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):

    task = Task.query.get_or_404(id)

    db.session.delete(task)
    db.session.commit()

    return redirect(url_for('index'))


# Edit Task
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    task = Task.query.get_or_404(id)

    if request.method == 'POST':

        task.title = request.form['title']
        task.description = request.form['description']

        db.session.commit()

        return redirect(url_for('index'))

    return render_template('edit.html', task=task)


# Mark Task as Completed or Pending
@app.route('/complete/<int:id>', methods=['POST'])
def complete(id):

    task = Task.query.get_or_404(id)

    task.completed = not task.completed

    db.session.commit()

    return redirect(url_for('index'))


# Run Application
if __name__ == '__main__':

    app.run(debug=True)