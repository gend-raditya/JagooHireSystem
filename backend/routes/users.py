from flask import Blueprint, request, jsonify
import bcrypt

users_bp = Blueprint('users', __name__)

# inject dari app.py
mysql = None
token_required = None
role_required = None
log_action = None

def init_users(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# ==============================
# USERS
# ==============================

@users_bp.route('/users', methods=['POST'])
def add_user():
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        data = request.json or {}

        required_fields = ['username', 'password', 'role']
        if not all(data.get(field) for field in required_fields):
            return jsonify({'message': 'Username, password, dan role wajib diisi'}), 400

        username = data['username']
        password = data['password']
        role = data['role']
        email = data.get('email', '')
        telp = data.get('telp', '')

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO users (username, password, role, email, telp, created_at) 
            VALUES (%s, %s, %s, %s, %s, NOW())
        """, (username, hashed_password, role, email, telp))

        user_id = cur.lastrowid
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Tambah user : {username}, user id : {user_id}', 'manage users')
        return jsonify({'message': 'User berhasil dibuat'}), 201

    return inner()


@users_bp.route('/users', methods=['GET'])
def get_users():
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        cur = mysql.connection.cursor()
        cur.execute("SELECT id,username,email,telp,role,created_at FROM users")
        users = cur.fetchall()
        cur.close()

        result = []
        for user in users:
            result.append({
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'telp': user[3],
                'role': user[4],
                'created_at': str(user[5])
            })

        return jsonify(result), 200

    return inner()


@users_bp.route('/users/<int:id>', methods=['PUT'])
def update_user(id):
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        data = request.json or {}

        required_fields = ['username', 'role']
        if not all(data.get(field) for field in required_fields):
            return jsonify({'message': 'Username dan role wajib diisi'}), 400

        username = data['username']
        role = data['role']
        email = data.get('email', '')
        telp = data.get('telp', '')
        password = data.get('password')

        cur = mysql.connection.cursor()

        if password:
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            cur.execute("""
                UPDATE users SET username=%s, role=%s, email=%s, telp=%s, password=%s 
                WHERE id=%s
            """, (username, role, email, telp, hashed_password, id))
        else:
            cur.execute("""
                UPDATE users SET username=%s, role=%s, email=%s, telp=%s 
                WHERE id=%s
            """, (username, role, email, telp, id))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Edit user, user id : {id}', 'manage users')
        return jsonify({'message': 'User berhasil diperbarui'}), 200

    return inner()


@users_bp.route('/users/<int:id>', methods=['DELETE'])
def delete_user(id):
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("SELECT id FROM users WHERE id=%s", (id,))
        if not cur.fetchone():
            cur.close()
            return jsonify({'message': 'User tidak ditemukan'}), 404

        cur.execute("DELETE FROM users WHERE id=%s", (id,))
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Hapus user, user id : {id}', 'manage users')
        return jsonify({'message': 'User berhasil dihapus'}), 200

    return inner()