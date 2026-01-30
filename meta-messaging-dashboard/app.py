"""
Meta Messaging Dashboard - Main Flask Application
A dashboard for WhatsApp Business API integration with Meta
"""
import os
import json
import secrets
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash

from config import config
from models import db, User, MetaConnection, MessageTemplate, MessageHistory
from meta_api import MetaAPIService, MetaAPIError


def create_app(config_name='default'):
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Setup Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Initialize Meta API Service
    meta_api = MetaAPIService(
        app_id=app.config['META_APP_ID'],
        app_secret=app.config['META_APP_SECRET'],
        redirect_uri=app.config['REDIRECT_URI']
    )
    
    # Make meta_api available in templates and views
    app.meta_api = meta_api
    
    # ==================== Helper Functions ====================
    
    def get_active_connection():
        """Get the active Meta connection for the current user"""
        if not current_user.is_authenticated:
            return None
        return MetaConnection.query.filter_by(
            user_id=current_user.id,
            is_connected=True
        ).first()
    
    # ==================== Authentication Routes ====================
    
    @app.route('/')
    def index():
        """Landing page"""
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        return render_template('index.html')
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """User registration"""
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            name = request.form.get('name', '').strip()
            
            # Validation
            if not email or not password:
                flash('Email and password are required.', 'error')
                return render_template('register.html')
            
            if len(password) < 8:
                flash('Password must be at least 8 characters.', 'error')
                return render_template('register.html')
            
            # Check if user exists
            if User.query.filter_by(email=email).first():
                flash('An account with this email already exists.', 'error')
                return render_template('register.html')
            
            # Create user
            user = User(email=email, name=name or email.split('@')[0])
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        
        return render_template('register.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """User login"""
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            remember = request.form.get('remember', False)
            
            user = User.query.filter_by(email=email).first()
            
            if user and user.check_password(password):
                login_user(user, remember=remember)
                next_page = request.args.get('next')
                flash('Welcome back!', 'success')
                return redirect(next_page or url_for('dashboard'))
            
            flash('Invalid email or password.', 'error')
        
        return render_template('login.html')
    
    @app.route('/logout')
    @login_required
    def logout():
        """User logout"""
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('index'))
    
    # ==================== Dashboard Routes ====================
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        """Main dashboard"""
        connection = get_active_connection()
        templates = []
        recent_messages = []
        
        if connection:
            templates = MessageTemplate.query.filter_by(connection_id=connection.id).limit(5).all()
            recent_messages = MessageHistory.query.filter_by(
                user_id=current_user.id
            ).order_by(MessageHistory.sent_at.desc()).limit(10).all()
        
        return render_template('dashboard.html', 
                             connection=connection,
                             templates=templates,
                             recent_messages=recent_messages)
    
    # ==================== Meta OAuth Routes ====================
    
    @app.route('/auth/connect')
    @login_required
    def connect_meta():
        """Initiate Meta OAuth flow"""
        # Generate state for CSRF protection
        state = secrets.token_urlsafe(32)
        session['oauth_state'] = state
        
        # Get authorization URL
        auth_url = meta_api.get_authorization_url(state)
        return redirect(auth_url)
    
    @app.route('/auth/callback')
    @login_required
    def oauth_callback():
        """Handle Meta OAuth callback"""
        # Verify state
        state = request.args.get('state')
        if state != session.get('oauth_state'):
            flash('Invalid OAuth state. Please try again.', 'error')
            return redirect(url_for('dashboard'))
        
        # Clear state
        session.pop('oauth_state', None)
        
        # Check for errors
        error = request.args.get('error')
        if error:
            error_reason = request.args.get('error_reason', 'Unknown error')
            error_description = request.args.get('error_description', '')
            flash(f'OAuth error: {error_reason}. {error_description}', 'error')
            return redirect(url_for('dashboard'))
        
        # Get authorization code
        code = request.args.get('code')
        if not code:
            flash('No authorization code received.', 'error')
            return redirect(url_for('dashboard'))
        
        try:
            # Exchange code for token
            token_data = meta_api.exchange_code_for_token(code)
            access_token = token_data.get('access_token')
            
            # Get long-lived token
            long_lived_data = meta_api.get_long_lived_token(access_token)
            access_token = long_lived_data.get('access_token')
            expires_in = long_lived_data.get('expires_in', 5184000)  # Default 60 days
            
            # Get user info
            user_info = meta_api.get_user_info(access_token)
            
            # Create or update connection
            connection = MetaConnection.query.filter_by(user_id=current_user.id).first()
            if not connection:
                connection = MetaConnection(user_id=current_user.id)
            
            connection.access_token = access_token
            connection.token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
            connection.meta_user_id = user_info.get('id')
            connection.meta_user_name = user_info.get('name')
            connection.is_connected = True
            connection.connection_status = 'connected'
            
            db.session.add(connection)
            db.session.commit()
            
            flash('Successfully connected to Meta!', 'success')
            return redirect(url_for('select_business_account'))
            
        except MetaAPIError as e:
            flash(f'Failed to connect: {e.message}', 'error')
            return redirect(url_for('dashboard'))
    
    @app.route('/auth/disconnect')
    @login_required
    def disconnect_meta():
        """Disconnect Meta account"""
        connection = get_active_connection()
        if connection:
            connection.is_connected = False
            connection.connection_status = 'disconnected'
            connection.access_token = None
            db.session.commit()
            flash('Meta account disconnected.', 'info')
        return redirect(url_for('dashboard'))
    
    # ==================== Business Account & Phone Setup ====================
    
    @app.route('/setup/business-accounts')
    @login_required
    def select_business_account():
        """Select WhatsApp Business Account"""
        connection = get_active_connection()
        if not connection:
            flash('Please connect your Meta account first.', 'warning')
            return redirect(url_for('dashboard'))
        
        try:
            waba_list = meta_api.get_whatsapp_business_accounts(connection.access_token)
            return render_template('select_business.html', 
                                 business_accounts=waba_list,
                                 connection=connection)
        except MetaAPIError as e:
            flash(f'Failed to fetch business accounts: {e.message}', 'error')
            return redirect(url_for('dashboard'))
    
    @app.route('/setup/select-waba', methods=['POST'])
    @login_required
    def select_waba():
        """Save selected WhatsApp Business Account"""
        connection = get_active_connection()
        if not connection:
            return jsonify({'error': 'Not connected'}), 400
        
        waba_id = request.form.get('waba_id')
        if not waba_id:
            flash('Please select a business account.', 'warning')
            return redirect(url_for('select_business_account'))
        
        connection.whatsapp_business_account_id = waba_id
        db.session.commit()
        
        return redirect(url_for('select_phone_number'))
    
    @app.route('/setup/phone-numbers')
    @login_required
    def select_phone_number():
        """Select phone number from WhatsApp Business Account"""
        connection = get_active_connection()
        if not connection or not connection.whatsapp_business_account_id:
            flash('Please select a business account first.', 'warning')
            return redirect(url_for('select_business_account'))
        
        try:
            phone_numbers = meta_api.get_phone_numbers(
                connection.access_token,
                connection.whatsapp_business_account_id
            )
            return render_template('select_phone.html',
                                 phone_numbers=phone_numbers,
                                 connection=connection)
        except MetaAPIError as e:
            flash(f'Failed to fetch phone numbers: {e.message}', 'error')
            return redirect(url_for('dashboard'))
    
    @app.route('/setup/select-phone', methods=['POST'])
    @login_required
    def select_phone():
        """Save selected phone number"""
        connection = get_active_connection()
        if not connection:
            return jsonify({'error': 'Not connected'}), 400
        
        phone_id = request.form.get('phone_id')
        phone_display = request.form.get('phone_display')
        
        if not phone_id:
            flash('Please select a phone number.', 'warning')
            return redirect(url_for('select_phone_number'))
        
        connection.phone_number_id = phone_id
        connection.phone_number_display = phone_display
        connection.phone_number_verified = True
        db.session.commit()
        
        # Sync templates
        try:
            sync_templates(connection)
            flash('Setup complete! Your WhatsApp Business is now connected.', 'success')
        except MetaAPIError as e:
            flash(f'Connected, but failed to sync templates: {e.message}', 'warning')
        
        return redirect(url_for('dashboard'))
    
    # ==================== Templates Routes ====================
    
    def sync_templates(connection):
        """Sync message templates from Meta"""
        templates = meta_api.get_message_templates(
            connection.access_token,
            connection.whatsapp_business_account_id
        )
        
        # Clear existing templates
        MessageTemplate.query.filter_by(connection_id=connection.id).delete()
        
        # Add new templates
        for tmpl in templates:
            template = MessageTemplate(
                connection_id=connection.id,
                template_id=tmpl.get('id'),
                name=tmpl.get('name'),
                language=tmpl.get('language'),
                status=tmpl.get('status'),
                category=tmpl.get('category'),
                components=json.dumps(tmpl.get('components', []))
            )
            db.session.add(template)
        
        db.session.commit()
        return len(templates)
    
    @app.route('/templates')
    @login_required
    def templates():
        """View all message templates"""
        connection = get_active_connection()
        if not connection:
            flash('Please connect your Meta account first.', 'warning')
            return redirect(url_for('dashboard'))
        
        templates = MessageTemplate.query.filter_by(connection_id=connection.id).all()
        return render_template('templates.html', 
                             templates=templates,
                             connection=connection)
    
    @app.route('/templates/sync')
    @login_required
    def sync_templates_route():
        """Manually sync templates"""
        connection = get_active_connection()
        if not connection:
            flash('Please connect your Meta account first.', 'warning')
            return redirect(url_for('dashboard'))
        
        try:
            count = sync_templates(connection)
            flash(f'Successfully synced {count} templates.', 'success')
        except MetaAPIError as e:
            flash(f'Failed to sync templates: {e.message}', 'error')
        
        return redirect(url_for('templates'))
    
    @app.route('/api/templates')
    @login_required
    def api_templates():
        """API endpoint to get templates"""
        connection = get_active_connection()
        if not connection:
            return jsonify({'error': 'Not connected'}), 400
        
        templates = MessageTemplate.query.filter_by(connection_id=connection.id).all()
        return jsonify({
            'templates': [{
                'id': t.id,
                'template_id': t.template_id,
                'name': t.name,
                'language': t.language,
                'status': t.status,
                'category': t.category,
                'components': json.loads(t.components) if t.components else []
            } for t in templates]
        })
    
    # ==================== Messaging Routes ====================
    
    @app.route('/send')
    @login_required
    def send_message_page():
        """Send message page"""
        connection = get_active_connection()
        if not connection:
            flash('Please connect your Meta account first.', 'warning')
            return redirect(url_for('dashboard'))
        
        templates = MessageTemplate.query.filter_by(
            connection_id=connection.id,
            status='APPROVED'
        ).all()
        
        return render_template('send_message.html',
                             templates=templates,
                             connection=connection)
    
    @app.route('/api/send', methods=['POST'])
    @login_required
    def api_send_message():
        """API endpoint to send a message"""
        connection = get_active_connection()
        if not connection:
            return jsonify({'error': 'Not connected'}), 400
        
        data = request.json
        to_phone = data.get('to_phone', '').strip()
        template_name = data.get('template_name')
        template_language = data.get('template_language', 'en_US')
        components = data.get('components', [])
        
        # Validate
        if not to_phone:
            return jsonify({'error': 'Recipient phone number is required'}), 400
        
        # Clean phone number (remove +, spaces, dashes)
        to_phone = ''.join(c for c in to_phone if c.isdigit())
        
        if not template_name:
            return jsonify({'error': 'Template is required'}), 400
        
        try:
            # Send message
            result = meta_api.send_template_message(
                access_token=connection.access_token,
                phone_number_id=connection.phone_number_id,
                to_phone=to_phone,
                template_name=template_name,
                language_code=template_language,
                components=components if components else None
            )
            
            # Log message
            message_id = result.get('messages', [{}])[0].get('id')
            history = MessageHistory(
                user_id=current_user.id,
                connection_id=connection.id,
                recipient_phone=to_phone,
                template_name=template_name,
                message_type='template',
                message_id=message_id,
                status='sent'
            )
            db.session.add(history)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message_id': message_id,
                'message': 'Message sent successfully!'
            })
            
        except MetaAPIError as e:
            # Log failed message
            history = MessageHistory(
                user_id=current_user.id,
                connection_id=connection.id,
                recipient_phone=to_phone,
                template_name=template_name,
                message_type='template',
                status='failed',
                error_message=e.message
            )
            db.session.add(history)
            db.session.commit()
            
            return jsonify({'error': e.message}), 400
    
    @app.route('/messages')
    @login_required
    def message_history():
        """View message history"""
        connection = get_active_connection()
        messages = MessageHistory.query.filter_by(
            user_id=current_user.id
        ).order_by(MessageHistory.sent_at.desc()).all()
        
        return render_template('message_history.html',
                             messages=messages,
                             connection=connection)
    
    # ==================== API Status Routes ====================
    
    @app.route('/api/connection-status')
    @login_required
    def api_connection_status():
        """Get current connection status"""
        connection = get_active_connection()
        if not connection:
            return jsonify({
                'connected': False,
                'message': 'No Meta account connected'
            })
        
        return jsonify({
            'connected': True,
            'meta_user_name': connection.meta_user_name,
            'phone_number': connection.phone_number_display,
            'waba_id': connection.whatsapp_business_account_id,
            'token_valid': connection.is_token_valid()
        })
    
    return app


# Create application instance
app = create_app(os.environ.get('FLASK_ENV', 'development'))


if __name__ == '__main__':
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config.get('DEBUG', True)
    )
