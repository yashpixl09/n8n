# Meta Messaging Dashboard

A Python Flask-based dashboard for WhatsApp Business API integration with Meta. This application allows you to connect your WhatsApp Business account, manage message templates, and send messages to customers.

## Features

- **User Authentication**: Secure registration and login system
- **Meta OAuth Integration**: Connect your Meta/Facebook account with proper OAuth flow
- **WhatsApp Business Account Selection**: Choose which business account to use
- **Phone Number Management**: Select and use your connected phone numbers
- **Template Management**: View and sync all your WhatsApp message templates
- **Send Messages**: Send template messages to any WhatsApp user
- **Message History**: Track all sent messages with delivery status
- **Modern UI**: Clean, responsive dashboard built with Bootstrap 5

## Prerequisites

Before using this dashboard, you need:

1. **Meta Developer Account**: Create one at [developers.facebook.com](https://developers.facebook.com/)
2. **Meta Business Account**: Set up at [business.facebook.com](https://business.facebook.com/)
3. **WhatsApp Business Account**: Configure in Meta Business Suite
4. **Meta App**: Create a new app with WhatsApp Business API access
5. **Approved Message Templates**: Create and get templates approved in Meta Business Suite

## Quick Start

### 1. Clone and Setup

```bash
cd meta-messaging-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Meta/Facebook App Configuration
META_APP_ID=your_meta_app_id
META_APP_SECRET=your_meta_app_secret

# Flask Configuration
SECRET_KEY=generate_a_random_secret_key

# OAuth Redirect URI (must match Meta App settings)
REDIRECT_URI=http://localhost:5000/auth/callback
```

### 3. Configure Meta App

In your Meta Developer Console:

1. Go to your app settings
2. Add **Facebook Login** product
3. Configure OAuth settings:
   - Valid OAuth Redirect URIs: `http://localhost:5000/auth/callback`
4. Add **WhatsApp** product
5. Configure the WhatsApp Business Account

Required Permissions:
- `whatsapp_business_management`
- `whatsapp_business_messaging`
- `business_management`

### 4. Run the Application

```bash
python app.py
```

The dashboard will be available at `http://localhost:5000`

## Usage Flow

### 1. Register/Login
Create an account or log in to your existing account.

### 2. Connect Meta Account
Click "Connect with Meta" to initiate the OAuth flow. You'll be redirected to Meta to authorize the application.

### 3. Select Business Account
After authorization, select your WhatsApp Business Account from the list.

### 4. Select Phone Number
Choose which phone number you want to use for sending messages.

### 5. View Templates
Your approved message templates will be synced automatically. You can manually sync them anytime.

### 6. Send Messages
Navigate to "Send Message", select a template, enter the recipient's phone number, and send!

## Project Structure

```
meta-messaging-dashboard/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── models.py              # Database models (SQLAlchemy)
├── meta_api.py            # Meta/WhatsApp API integration
├── requirements.txt       # Python dependencies
├── .env.example           # Example environment file
├── templates/             # HTML templates
│   ├── base.html          # Base template with layout
│   ├── index.html         # Landing page
│   ├── login.html         # Login page
│   ├── register.html      # Registration page
│   ├── dashboard.html     # Main dashboard
│   ├── select_business.html # Business account selection
│   ├── select_phone.html  # Phone number selection
│   ├── templates.html     # Message templates list
│   ├── send_message.html  # Send message form
│   └── message_history.html # Message history
└── static/               # Static files (CSS, JS)
```

## API Endpoints

### Authentication
- `POST /register` - Register new user
- `POST /login` - User login
- `GET /logout` - User logout

### Meta OAuth
- `GET /auth/connect` - Start OAuth flow
- `GET /auth/callback` - OAuth callback
- `GET /auth/disconnect` - Disconnect Meta account

### Setup
- `GET /setup/business-accounts` - List business accounts
- `POST /setup/select-waba` - Select business account
- `GET /setup/phone-numbers` - List phone numbers
- `POST /setup/select-phone` - Select phone number

### Templates
- `GET /templates` - View templates
- `GET /templates/sync` - Sync templates from Meta
- `GET /api/templates` - Get templates (JSON)

### Messaging
- `GET /send` - Send message page
- `POST /api/send` - Send a message
- `GET /messages` - Message history

### Status
- `GET /api/connection-status` - Check connection status

## Security Considerations

- Store `META_APP_SECRET` securely and never commit it to version control
- Use HTTPS in production
- Generate a strong `SECRET_KEY` for Flask sessions
- Access tokens are stored encrypted in the database
- OAuth state parameter prevents CSRF attacks

## Troubleshooting

### "No WhatsApp Business Accounts Found"
- Ensure your Meta Business Account has a WhatsApp Business Account attached
- Check that your Meta App has the WhatsApp Business API product added

### "No Phone Numbers Found"
- Add and verify a phone number in WhatsApp Manager
- Ensure the phone number is properly configured in your WhatsApp Business Account

### OAuth Errors
- Verify the redirect URI matches exactly in both your `.env` and Meta App settings
- Ensure all required permissions are requested

### Template Not Sending
- Only `APPROVED` templates can be used for messaging
- Check template language code matches your selection
- Ensure the recipient phone number includes country code

## Production Deployment

For production:

1. Set `FLASK_ENV=production` in `.env`
2. Use a production WSGI server (gunicorn is included):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
3. Use PostgreSQL or MySQL instead of SQLite
4. Configure HTTPS with a valid SSL certificate
5. Update the redirect URI to your production domain

## License

MIT License - Feel free to use and modify for your needs.

## Support

For Meta/WhatsApp API issues, refer to the official documentation:
- [Meta for Developers](https://developers.facebook.com/docs/)
- [WhatsApp Business API](https://developers.facebook.com/docs/whatsapp/)
