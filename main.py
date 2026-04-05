from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from fastapi.middleware.cors import CORSMiddleware
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ContactForm(BaseModel):
    name: str
    email: EmailStr
    project_type: str = None
    message: str

# --- CONFIGURATION ---
# The address where all contact form messages will be delivered
RECIPIENT_EMAIL = "LumoraTeam@Outlook.com"

# Using Gmail as the sender engine
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = os.getenv("LUMORA_SENDER_EMAIL", "lumorawebsender@gmail.com")
SMTP_PASSWORD = os.getenv("LUMORA_SENDER_PASSWORD", "ikbt ittu fjad hlmk")

@app.post("/send-email")
async def send_email(form: ContactForm):
    print(f"Incoming request from: {form.email}")
    try:
        # Create the email message
        msg = MIMEMultipart()
        msg["From"] = SMTP_USER
        msg["To"] = RECIPIENT_EMAIL
        msg["Subject"] = f"New Message from {form.name} via Lumora Website"
        msg["Reply-To"] = form.email # So you can reply directly to the user

        body = f"""
        New message received:
        
        Name: {form.name}
        Email: {form.email}
        Project Type: {form.project_type or 'N/A'}
        
        Message:
        {form.message}
        """
        msg.attach(MIMEText(body, "plain"))

        # Connect to SMTP server and send
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()

        return {"status": "success", "message": "Email sent to LumoraTeam@Outlook.com"}
    except Exception as e:
        print(f"Error sending email: {e}")
        # In case of authentication error, we'll return a clear message
        raise HTTPException(status_code=500, detail=f"SMTP Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
