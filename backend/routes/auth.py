from flask import Blueprint, request, jsonify
import bcrypt, jwt
from datetime import datetime, timedelta

auth_bp = Blueprint('auth', __name__)

def init_auth(mysql, app, token_required):

    @auth_bp.route('/login', methods=['POST'])
    def login():
        data = request.json or {}
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return jsonify({'message': 'username and password required'}), 400

        cur = mysql.connection.cursor()
        cur.execute("SELECT id, password, role FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close()

        if not user:
            return jsonify({'message': 'Invalid credentials'}), 401

        stored_hash = user[1]
        if isinstance(stored_hash, str):
            stored_hash_bytes = stored_hash.encode('utf-8')
        else:
            stored_hash_bytes = stored_hash

        if bcrypt.checkpw(password.encode('utf-8'), stored_hash_bytes):
            token = jwt.encode({
                'user_id': user[0],
                'role': user[2],
                'exp': datetime.utcnow() + timedelta(hours=8)
            }, app.config['SECRET_KEY'], algorithm='HS256')

            return jsonify({
                'token': token,
                'user_id': user[0],
                'role': user[2]
            })

        return jsonify({'message': 'Invalid credentials'}), 401


    @auth_bp.route('/register_initial', methods=['POST'])
    def register_initial():
        data = request.json or {}
        username = data.get('username')
        password = data.get('password')
        role = data.get('role', 'HCM')
        email = data.get('email')
        telp = data.get('telp')

        if not (username and password):
            return jsonify({'message': 'username and password required'}), 400

        # 🔒 biar cuma bisa 1x
        cur = mysql.connection.cursor()
        cur.execute("SELECT COUNT(*) FROM users")
        total = cur.fetchone()[0]

        if total > 0:
            return jsonify({'message': 'Admin already exists'}), 403

        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        cur.execute("""
            INSERT INTO users(username,password,role,email,telp,created_at) 
            VALUES (%s,%s,%s,%s,%s,NOW())
        """, (username, hashed, role, email, telp))

        mysql.connection.commit()
        cur.close()

        return jsonify({'message': 'Initial user created'})


    @auth_bp.route('/logout', methods=['POST'])
    @token_required
    def logout(current_user):
        return jsonify({'message': 'Logged out successfully'})