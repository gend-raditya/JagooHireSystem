from flask import Blueprint, jsonify, request

notification_bp = Blueprint('notifications', __name__)

def init_notification(mysql_instance, token_required_decorator):
    global mysql, token_required
    mysql = mysql_instance
    token_required = token_required_decorator

# 1. Ambil Notifikasi
@notification_bp.route('/notifications', methods=['GET'])
def get_notifications():
    @token_required
    def decorated(current_user):
        try:
            role = current_user.get('role').lower()
            cur = mysql.connection.cursor()
            cur.execute("""
                SELECT id, title, message, is_read, created_at 
                FROM notifications 
                WHERE target_role=%s AND is_read = 0
                ORDER BY created_at DESC
            """, (role,))
            
            results = []
            for row in cur.fetchall():
                results.append({
                    'id': row[0], 'title': row[1], 'message': row[2], 
                    'is_read': row[3], 'created_at': str(row[4])
                })
            cur.close()
            return jsonify(results), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return decorated()

# 2. Tandai Sudah Dibaca (Saat lonceng diklik)
@notification_bp.route('/notifications/read', methods=['POST'])
def mark_as_read():
    @token_required
    def decorated(current_user):
        try:
            role = current_user.get('role').lower()
            cur = mysql.connection.cursor()
            # Ubah 0 menjadi 1
            cur.execute("UPDATE notifications SET is_read = 1 WHERE target_role = %s AND is_read = 0", (role,))
            mysql.connection.commit()
            cur.close()
            return jsonify({"message": "Success"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return decorated()