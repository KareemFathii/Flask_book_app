import os 
from flask import Flask 
from celery import Celery, Task
import redis
from models import db, Book, Author, Review
app = Flask(__name__)


r = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)



def celery_init_app(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args: object, **kwargs: object) -> object:
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object(app.config["CELERY"])
    celery_app.set_default()
    app.extensions["celery"] = celery_app
    return celery_app



app = Flask(__name__)
app.config.from_mapping(
    CELERY=dict(
        broker_url="redis://localhost",
        result_backend="redis://localhost",
        task_ignore_result=True,
    ),
)
celery_app = celery_init_app(app)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Create the database inside the current project folder
DATABASE_PATH = os.path.join(BASE_DIR, "books.db")

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DATABASE_PATH}"

db.init_app(app)

with app.app_context():
    db.create_all()
    
    
from web import *
from tasks import send_notification_book


if __name__ == "__main__":
    app.run(debug=True)