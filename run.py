from app import create_app, db
from app.models import User, Challenge, Category, Submission, Announcement

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db, 
        'User': User, 
        'Challenge': Challenge, 
        'Category': Category,
        'Submission': Submission,
        'Announcement': Announcement
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)