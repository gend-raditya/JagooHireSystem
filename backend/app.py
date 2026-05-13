from flask_cors import CORS
from flask import Flask, jsonify, request
from flask_mysqldb import MySQL
from functools import wraps
from datetime import datetime, timedelta
from routes.auth import auth_bp, init_auth
from routes.users import users_bp, init_users
from routes.candidates import candidates_bp, init_candidates
from routes.requests import requests_bp, init_requests
from routes.request_candidates import request_candidates_bp, init_request_candidates
from routes.aptitude_tests import aptitude_bp, init_aptitude
from routes.technical import technical_bp, init_technical
from routes.professional import professional_bp, init_professional
from routes.feedbacks import feedbacks_bp, init_feedbacks
from routes.dashboard import dashboard_bp, init_dashboard
from routes.audit_logs import audit_logs_bp, init_audit_logs
from routes.profile import profile_bp, init_profile
from routes.notifications import notification_bp, init_notification
import jwt, bcrypt, os
import pytz

print("Flask server timezone:", datetime.now().astimezone().tzinfo)
# ==============================
# Config
# ==============================
app = Flask(__name__)
# Ganti baris CORS lama dengan yang ini
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'recruitment_system'
app.config['SECRET_KEY'] = 'jagoohire' 
mysql = MySQL(app)

# ==============================
# Helpers
# ==============================
def log_action(user_id, action, table_name, record_id=None, old_values=None, new_values=None):
    try:
        cur = mysql.connection.cursor()
        
        # Build detailed action description
        action_description = action
        if record_id:
            action_description += f" record_id={record_id}"
        if old_values and new_values:
            action_description += f" - changed: {old_values} -> {new_values}"
        
        cur.execute("""
            INSERT INTO audit_logs (user_id, action, table_name, timestamp)
            VALUES (%s, %s, %s, NOW())
        """, (user_id, action_description, table_name))
        
        mysql.connection.commit()
        cur.close()
        return True
    except Exception as e:
        print(f"Error logging action: {e}")
        return False

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token_header = request.headers.get('Authorization')
        if not token_header:
            return jsonify({'message': 'Token missing'}), 401
        token = token_header.replace("Bearer ", "")
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = {'user_id': data.get('user_id'), 'role': data.get('role')}
        except Exception as e:
            return jsonify({'message': 'Invalid token', 'error': str(e)}), 401
        return f(current_user, *args, **kwargs)
    return decorated

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def wrapper(current_user, *args, **kwargs):
            if current_user.get('role') not in roles:
                return jsonify({'message': 'Access denied'}), 403
            return f(current_user, *args, **kwargs)
        return wrapper
    return decorator

init_auth(mysql, app, token_required)
app.register_blueprint(auth_bp)

init_users(mysql, token_required, role_required, log_action)
app.register_blueprint(users_bp)

init_candidates(mysql, token_required, role_required, log_action)
app.register_blueprint(candidates_bp)

init_requests(mysql, token_required, role_required, log_action)
app.register_blueprint(requests_bp)

init_request_candidates(mysql, token_required, role_required, log_action)
app.register_blueprint(request_candidates_bp)

init_aptitude(mysql, token_required, role_required, log_action)
app.register_blueprint(aptitude_bp)

init_technical(mysql, token_required, role_required, log_action)
app.register_blueprint(technical_bp)

init_professional(mysql, token_required, role_required, log_action)
app.register_blueprint(professional_bp)

init_feedbacks(mysql, token_required, role_required, log_action)
app.register_blueprint(feedbacks_bp)

init_dashboard(mysql, token_required)
app.register_blueprint(dashboard_bp)

init_audit_logs(mysql, token_required, role_required)
app.register_blueprint(audit_logs_bp)

init_profile(mysql, token_required, log_action)
app.register_blueprint(profile_bp)

init_notification(mysql, token_required)
app.register_blueprint(notification_bp)
# ==============================
# Run
# ==============================
if __name__ == '__main__':
    app.run(debug=True, port=5000)
