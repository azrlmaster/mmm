from app import create_app, db
from app.models import User, Event, Comment, Page, ContactSubmission

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Event': Event, 'Comment': Comment, 'Page': Page, 'ContactSubmission': ContactSubmission}


if __name__ == '__main__':
    app.run()
