import os
import smtplib
import logging
import requests
from email.message import EmailMessage

# Set up safe fallback logger
logger = logging.getLogger("Notifications")
logger.setLevel(logging.INFO)
if not logger.handlers:
    ch = logging.StreamHandler()
    formatter = logging.Formatter('[%(levelname)s] %(name)s: %(message)s')
    ch.setFormatter(formatter)
    logger.addHandler(ch)

class NotificationService:
    @staticmethod
    def send_email(to_email, subject, body):
        mail_username = os.environ.get('MAIL_USERNAME')
        mail_password = os.environ.get('MAIL_PASSWORD')
        
        if not mail_username or not mail_password:
            logger.info(f"SAFE FALLBACK (No Email Credentials) -> Would have sent email to {to_email}")
            logger.info(f"Subject: {subject}")
            logger.info(f"Body: {body}")
            return
            
        try:
            msg = EmailMessage()
            msg.set_content(body)
            msg['Subject'] = subject
            msg['From'] = mail_username
            msg['To'] = to_email
            
            # Using Gmail SMTP as standard
            server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
            server.login(mail_username, mail_password)
            server.send_message(msg)
            server.quit()
            logger.info(f"Email successfully sent to {to_email}")
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")

    @staticmethod
    def send_sms(to_phone, message):
        if not to_phone:
            return
            
        account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        from_phone = os.environ.get('TWILIO_PHONE_NUMBER')
        
        if not account_sid or not auth_token or not from_phone:
            logger.info(f"SAFE FALLBACK (No Twilio Credentials) -> Would have sent SMS to {to_phone}")
            logger.info(f"Message: {message}")
            return
            
        try:
            from twilio.rest import Client
            client = Client(account_sid, auth_token)
            message = client.messages.create(
                body=message,
                from_=from_phone,
                to=to_phone
            )
            logger.info(f"SMS successfully sent to {to_phone} (SID: {message.sid})")
        except Exception as e:
            logger.error(f"Failed to send SMS to {to_phone}: {str(e)}")

    @classmethod
    def notify_new_assignment(cls, students, assignment_title, due_date, faculty_name):
        subject = f"New Assignment Posted: {assignment_title}"
        body = f"Hello,\n\nYour faculty {faculty_name} has just posted a new assignment: '{assignment_title}'.\n\nIt is due on {due_date.strftime('%B %d, %Y')}.\n\nPlease log in to the Akshara Academy portal to view the details and submit your work.\n\nBest,\nAkshara Academy"
        wa_msg = f"📝 *Akshara Academy*\n\n{faculty_name} posted a new assignment: *{assignment_title}* due on *{due_date.strftime('%b %d, %Y')}*.\nLog in to the portal to view details and submit!"
        
        for student in students:
            if student.email:
                cls.send_email(student.email, subject, body)
            if student.phone:
                cls.send_whatsapp(student.phone, wa_msg)

    @staticmethod
    def send_whatsapp(to_phone, message):
        if not to_phone:
            return
            
        # Periskope requires digits only for chat_id (e.g. 918142944449@c.us)
        clean_phone = ''.join(filter(str.isdigit, to_phone))
        if len(clean_phone) == 10:
            clean_phone = f"91{clean_phone}"
            
        api_key = os.environ.get('PERISKOPE_API_KEY')
        sender_phone = os.environ.get('PERISKOPE_SENDER_PHONE')
        
        # Ensure sender_phone has country code (like we do for destination)
        if sender_phone:
            clean_sender = ''.join(filter(str.isdigit, sender_phone))
            if len(clean_sender) == 10:
                sender_phone = f"91{clean_sender}"
            else:
                sender_phone = clean_sender
        
        if not api_key or not sender_phone:
            logger.info(f"SAFE FALLBACK (No Periskope Credentials) -> Would have sent WhatsApp to {clean_phone}")
            logger.info(f"WhatsApp Message: {message}")
            return
            
        try:
            url = "https://api.periskope.app/v1/messages/send"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "x-phone": sender_phone
            }
            payload = {
                "chat_id": f"{clean_phone}@c.us",
                "message": message
            }
            response = requests.post(url, json=payload, headers=headers)
            if response.status_code in [200, 201, 202]:
                logger.info(f"WhatsApp successfully sent to {clean_phone}")
            else:
                logger.error(f"Failed to send WhatsApp to {clean_phone}: HTTP {response.status_code} - {response.text}")
        except Exception as e:
            logger.error(f"Failed to send WhatsApp to {clean_phone}: {str(e)}")

    @classmethod
    def notify_new_announcement(cls, students, announcement_title, faculty_name):
        subject = f"New Announcement: {announcement_title}"
        body = f"Hello,\n\nYour faculty {faculty_name} has just posted a new announcement: '{announcement_title}'.\n\nPlease log in to the Akshara Academy portal to view the details.\n\nBest,\nAkshara Academy"
        wa_msg = f"📢 *Akshara Academy*\n\n{faculty_name} posted a new announcement: *{announcement_title}*.\nLog in to the portal to view it!"
        
        for student in students:
            if student.email:
                cls.send_email(student.email, subject, body)
            if student.phone:
                cls.send_whatsapp(student.phone, wa_msg)

    @classmethod
    def notify_new_meeting(cls, students, meeting_topic, meeting_time, faculty_name):
        subject = f"New Live Class Scheduled: {meeting_topic}"
        body = f"Hello,\n\nYour faculty {faculty_name} has scheduled a new live class: '{meeting_topic}'.\n\nIt is scheduled for {meeting_time.strftime('%B %d, %Y at %I:%M %p')}.\n\nPlease log in to the Akshara Academy portal to get the meeting link.\n\nBest,\nAkshara Academy"
        wa_msg = f"📹 *Akshara Academy Live Class*\n\n{faculty_name} scheduled a new live class: *{meeting_topic}* for *{meeting_time.strftime('%b %d at %I:%M %p')}*.\nLog in to the portal for the link!"
        
        for student in students:
            if student.email:
                cls.send_email(student.email, subject, body)
            if student.phone:
                cls.send_whatsapp(student.phone, wa_msg)
