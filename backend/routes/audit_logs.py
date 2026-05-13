from flask import Blueprint, jsonify

audit_logs_bp = Blueprint('audit_logs', __name__)

mysql = None
token_required = None
role_required = None


def init_audit_logs(mysql_instance, token_func, role_func):
    global mysql, token_required, role_required
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func


# ==============================
# GET AUDIT LOGS (HCM ONLY)
# ==============================
@audit_logs_bp.route('/audit_logs', methods=['GET'])
def get_audit_logs():
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT 
                al.id,
                u.username,
                al.action,
                al.table_name,
                al.timestamp
            FROM audit_logs al
            LEFT JOIN users u ON al.user_id = u.id
            ORDER BY al.timestamp DESC
        """)

        logs = cur.fetchall()
        cur.close()

        result = [{
            'id': l[0],
            'username': l[1],
            'action': l[2],
            'table_name': l[3],
            'timestamp': str(l[4])
        } for l in logs]

        return jsonify(result), 200

    return inner()