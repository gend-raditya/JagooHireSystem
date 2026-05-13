from flask import Blueprint, request, jsonify
import bcrypt

profile_bp = Blueprint('profile', __name__)

mysql = None
token_required = None
log_action = None


def init_profile(mysql_instance, token_func, log_func):
    global mysql, token_required, log_action
    mysql = mysql_instance
    token_required = token_func
    log_action = log_func


# ==============================
# GET PROFILE
# ==============================
@profile_bp.route('/profile', methods=['GET'])
def get_profile():
    @token_required
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT id, username, email, telp, role, created_at 
            FROM users WHERE id=%s
        """, (current_user['user_id'],))

        user = cur.fetchone()
        cur.close()

        if not user:
            return jsonify({'message': 'User not found'}), 404

        return jsonify({
            'id': user[0],
            'username': user[1],
            'email': user[2],
            'telp': user[3],
            'role': user[4],
            'created_at': str(user[5])
        })

    return inner()


# ==============================
# UPDATE PROFILE
# ==============================
@profile_bp.route('/profile', methods=['PUT'])
def update_profile():
    @token_required
    def inner(current_user):
        data = request.json or {}

        cur = mysql.connection.cursor()

        cur.execute("""
            UPDATE users 
            SET username=%s, email=%s, telp=%s 
            WHERE id=%s
        """, (data.get('username'), data.get('email'), data.get('telp'), current_user['user_id']))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], 'Edit profil', 'profil')

        return jsonify({'message': 'Profile updated'})

    return inner()


# ==============================
# CHANGE PASSWORD
# ==============================
@profile_bp.route('/profile/password', methods=['PUT'])
def change_password():
    @token_required
    def inner(current_user):
        data = request.json or {}

        cur = mysql.connection.cursor()

        cur.execute("SELECT password FROM users WHERE id=%s", (current_user['user_id'],))
        user = cur.fetchone()

        if not user:
            return jsonify({'message': 'User not found'}), 404

        if not bcrypt.checkpw(data['current_password'].encode(), user[0].encode()):
            return jsonify({'message': 'Password salah'}), 400

        hashed = bcrypt.hashpw(data['new_password'].encode(), bcrypt.gensalt()).decode()

        cur.execute("UPDATE users SET password=%s WHERE id=%s", (hashed, current_user['user_id']))
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], 'Ganti password', 'users')

        return jsonify({'message': 'Password updated'})

    return inner()