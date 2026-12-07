import time
from app import celery_app
# from celery import shared_task
# @shared_task(ignore_result=False)

@celery_app.task(name="send_notification_book")
def send_notification_book(book_id , book_title):
    # Simulate sending a notification (e.g., email, push notification)
    print(f"Notification sent for book ID: {book_id}, Title: {book_title}")
    time.sleep(5)  # Simulate a delay for sending the notification
    for i in range(20):
        time.sleep(1)  # Simulate delay for each step
        print(f"Notification progress: {i+1}/20")  # Simulate delay for each step
    
    print(f"Notification completed successfully for book ID: {book_id}")
    