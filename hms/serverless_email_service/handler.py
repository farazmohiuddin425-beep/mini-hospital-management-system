import json
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header

def send_email(event, context):
    """
    Serverless function to send REAL emails for HMS.
    """
    try:
        # Parse the incoming request
        if 'body' in event:
            body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
        else:
            # For local testing
            body = event.get('body', {})
        
        email_type = body.get('type')
        recipient = body.get('recipient')
        data = body.get('data', {})
        
        # Validate required fields
        if not email_type or not recipient:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'Missing required fields: type and recipient'})
            }
        
        # Email configuration from environment variables
        smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.environ.get('SMTP_PORT', '587'))
        sender_email = os.environ.get('SENDER_EMAIL')
        sender_password = os.environ.get('SENDER_PASSWORD')
        sender_name = os.environ.get('SENDER_NAME', 'Hospital Management System')
        
        # Validate email configuration
        if not sender_email or not sender_password:
            print("WARNING: Email configuration missing. Printing to console instead.")
            # Fall back to simulation mode
            return simulate_email(email_type, recipient, data)
        
        # Create message based on type
        if email_type == "SIGNUP_WELCOME":
            subject = "Welcome to Hospital Management System!"
            body_html = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #007bff;">Welcome to Hospital Management System!</h2>
                        <p>Dear <strong>{data.get('username', 'User')}</strong>,</p>
                        <p>Welcome to our Hospital Management System! You can now log in and start using our services.</p>
                        <div style="background-color: #f8f9fa; padding: 15px; border-left: 4px solid #007bff; margin: 20px 0;">
                            <h3>Getting Started</h3>
                            <ul>
                                <li>Log in to your account</li>
                                <li>Browse available doctors</li>
                                <li>Book appointments</li>
                                <li>Manage your health records</li>
                            </ul>
                        </div>
                        <p>If you have any questions, feel free to contact our support team.</p>
                        <p>Best regards,<br/><strong>HMS Team</strong></p>
                        <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                        <p style="font-size: 12px; color: #666;">
                            This is an automated message. Please do not reply to this email.
                        </p>
                    </div>
                </body>
            </html>
            """
            body_text = f"""
            Welcome to Hospital Management System!

            Dear {data.get('username', 'User')},

            Welcome to our Hospital Management System! You can now log in and start using our services.

            Getting Started:
            - Log in to your account
            - Browse available doctors
            - Book appointments
            - Manage your health records

            If you have any questions, feel free to contact our support team.

            Best regards,
            HMS Team

            ---
            This is an automated message. Please do not reply to this email.
            """
        elif email_type == "BOOKING_CONFIRMATION":
            subject = "Appointment Confirmation"
            body_html = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #28a745;">Appointment Confirmed</h2>
                        <p>Hello <strong>{data.get('patient_name', 'Patient')}</strong>,</p>
                        <p>Your appointment has been successfully confirmed. Here are the details:</p>
                        
                        <div style="background-color: #d4edda; padding: 20px; border-radius: 5px; margin: 20px 0;">
                            <h3 style="color: #155724; margin-top: 0;">Appointment Details</h3>
                            <table style="width: 100%; border-collapse: collapse;">
                                <tr>
                                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;"><strong>Doctor:</strong></td>
                                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">Dr. {data.get('doctor_name', 'Doctor')}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;"><strong>Date:</strong></td>
                                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{data.get('date', 'N/A')}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px;"><strong>Time:</strong></td>
                                    <td style="padding: 8px;">{data.get('start_time', 'N/A')} - {data.get('end_time', 'N/A')}</td>
                                </tr>
                            </table>
                        </div>
                        
                        <div style="background-color: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0;">
                            <h3 style="color: #856404; margin-top: 0;">Important Information</h3>
                            <ul>
                                <li>Please arrive 15 minutes early for your appointment</li>
                                <li>Bring your ID and any relevant medical documents</li>
                                <li>If you need to reschedule, please contact us at least 24 hours in advance</li>
                            </ul>
                        </div>
                        
                        <p>We look forward to seeing you!</p>
                        <p>Best regards,<br/><strong>HMS Team</strong></p>
                        
                        <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                        <p style="font-size: 12px; color: #666;">
                            This is an automated message. Please do not reply to this email.
                        </p>
                    </div>
                </body>
            </html>
            """
            body_text = f"""
            Appointment Confirmed

            Hello {data.get('patient_name', 'Patient')},

            Your appointment has been successfully confirmed. Here are the details:

            Appointment Details:
            Doctor: Dr. {data.get('doctor_name', 'Doctor')}
            Date: {data.get('date', 'N/A')}
            Time: {data.get('start_time', 'N/A')} - {data.get('end_time', 'N/A')}

            Important Information:
            - Please arrive 15 minutes early for your appointment
            - Bring your ID and any relevant medical documents
            - If you need to reschedule, please contact us at least 24 hours in advance

            We look forward to seeing you!

            Best regards,
            HMS Team

            ---
            This is an automated message. Please do not reply to this email.
            """
        else:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'Invalid email type'})
            }
        
        # Create email message with both HTML and plain text
        message = MIMEMultipart("alternative")
        message["From"] = f"{sender_name} <{sender_email}>"
        message["To"] = recipient
        message["Subject"] = Header(subject, 'utf-8')
        
        # Add HTML and plain text parts
        part1 = MIMEText(body_text, "plain", 'utf-8')
        part2 = MIMEText(body_html, "html", 'utf-8')
        message.attach(part1)
        message.attach(part2)
        
        # Send email via SMTP
        print(f"Connecting to SMTP server: {smtp_server}:{smtp_port}")
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            print(f"Logging in as: {sender_email}")
            server.login(sender_email, sender_password)
            print(f"Sending email to: {recipient}")
            server.send_message(message)
        
        print(f"Email sent successfully to {recipient}")
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'message': 'Email sent successfully'})
        }
        
    except smtplib.SMTPAuthenticationError as e:
        error_msg = f"SMTP Authentication failed: {str(e)}"
        print(error_msg)
        return {
            'statusCode': 401,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Email authentication failed. Check your credentials.'})
        }
    except smtplib.SMTPRecipientsRefused as e:
        error_msg = f"Recipient refused: {str(e)}"
        print(error_msg)
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Invalid recipient email address'})
        }
    except Exception as e:
        error_msg = f"Error sending email: {str(e)}"
        print(error_msg)
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to send email: {str(e)}'})
        }

def simulate_email(email_type, recipient, data):
    """
    Fallback function to simulate email sending when SMTP is not configured.
    """
    print(f"=== EMAIL SIMULATION (SMTP not configured) ===")
    print(f"Type: {email_type}")
    print(f"To: {recipient}")
    print(f"Data: {json.dumps(data, indent=2)}")
    print(f"=== END EMAIL SIMULATION ===")
    
    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps({
            'message': 'Email simulated (SMTP not configured)',
            'simulation': True
        })
    }