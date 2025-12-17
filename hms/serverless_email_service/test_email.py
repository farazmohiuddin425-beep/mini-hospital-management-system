import smtplib
from email.mime.text import MIMEText

# Replace with your ACTUAL credentials
smtp_server = "smtp.gmail.com"
smtp_port = 587
sender_email = "innocensaqib@gmail.com"        # CHANGE THIS
sender_password = "byvj zwga okxo lsul"             # CHANGE THIS
recipient = "habeebbinmohsin888@gmail.com"                    # CHANGE THIS to your email

try:
    print(f"Testing email from {sender_email} to {recipient}")
    print(f"SMTP Server: {smtp_server}:{smtp_port}")
    
    message = MIMEText("Test email from HMS - If you received this, SMTP is working!")
    message["Subject"] = "HMS Email Test"
    message["From"] = sender_email
    message["To"] = recipient

    print("Connecting to SMTP server...")
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        print("Starting TLS...")
        server.starttls()
        print("Logging in...")
        server.login(sender_email, sender_password)
        print("Sending email...")
        server.send_message(message)
    
    print("✅ SUCCESS: Email sent successfully!")
    print("Check your inbox (and spam folder)!")
    
except smtplib.SMTPAuthenticationError as e:
    print("❌ AUTHENTICATION ERROR:")
    print("Possible causes:")
    print("- Wrong email address")
    print("- Wrong password (should be App Password, not regular password)")
    print("- 2FA not enabled")
    print("- App Password not generated")
    print(f"Error details: {e}")
    
except smtplib.SMTPRecipientsRefused as e:
    print("❌ RECIPIENT ERROR:")
    print("Invalid recipient email address")
    print(f"Error details: {e}")
    
except smtplib.SMTPException as e:
    print("❌ SMTP ERROR:")
    print(f"SMTP error: {e}")
    
except Exception as e:
    print("❌ GENERAL ERROR:")
    print(f"Unexpected error: {e}")
    import traceback
    traceback.print_exc()