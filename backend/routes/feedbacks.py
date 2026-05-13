from flask import Blueprint, request, jsonify

feedbacks_bp = Blueprint('feedbacks', __name__)

# dependency
mysql = None
token_required = None
role_required = None
log_action = None


def init_feedbacks(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# ==============================
# 1. GET CANDIDATES FOR FEEDBACK
# ==============================
@feedbacks_bp.route('/candidates/for-feedback', methods=['GET'])
def get_candidates_for_feedback():
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT 
                c.id, c.name, c.email, c.no_telp, c.domisili,
                c.status, c.created_at,
                CASE WHEN f.id IS NOT NULL THEN TRUE ELSE FALSE END
            FROM candidates c
            LEFT JOIN feedbacks f ON c.id = f.candidate_id
            ORDER BY c.created_at DESC
        """)

        rows = cur.fetchall()
        cur.close()

        data = [{
            "candidate_id": r[0],
            "name": r[1],
            "email": r[2],
            "telepon": r[3],
            "domisili": r[4],
            "status": r[5],
            "created_at": r[6].isoformat() if r[6] else None,
            "already_feedback": bool(r[7])
        } for r in rows]

        return jsonify({"success": True, "total": len(data), "data": data}), 200

    return inner()


# ==============================
# 2. CREATE FEEDBACK
# ==============================
@feedbacks_bp.route('/feedbacks', methods=['POST'])
def create_feedback():
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        data = request.get_json()

        candidate_id = data.get('candidate_id')
        rating = data.get('rating')
        comment = data.get('comment', '')

        if not candidate_id or rating is None:
            return jsonify({'message': 'candidate_id dan rating wajib'}), 400

        try:
            rating = float(rating)
            if rating < 0 or rating > 5:
                return jsonify({'message': 'Rating 0-5'}), 400
        except:
            return jsonify({'message': 'Rating harus angka'}), 400

        cur = mysql.connection.cursor()

        cur.execute("SELECT id FROM candidates WHERE id=%s", (candidate_id,))
        if not cur.fetchone():
            return jsonify({'message': 'Kandidat tidak ditemukan'}), 404

        cur.execute("""
            INSERT INTO feedbacks (candidate_id, given_by, rating, comment, created_at)
            VALUES (%s,%s,%s,%s,NOW())
        """, (candidate_id, current_user['user_id'], rating, comment))

        mysql.connection.commit()
        new_id = cur.lastrowid
        cur.close()

        log_action(current_user['user_id'], f'Feedback kandidat {candidate_id}', 'feedbacks')

        return jsonify({"success": True, "feedback_id": new_id}), 201

    return inner()


# ==============================
# 3. GET ALL FEEDBACKS
# ==============================
@feedbacks_bp.route('/feedbacks', methods=['GET'])
def get_all_feedbacks():
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT 
                f.id, f.rating, f.comment, f.created_at,
                c.id, c.name, c.email, c.no_telp, c.domisili, c.status,
                u.username
            FROM feedbacks f
            JOIN candidates c ON f.candidate_id = c.id
            JOIN users u ON f.given_by = u.id
            ORDER BY f.created_at DESC
        """)

        rows = cur.fetchall()
        cur.close()

        data = [{
            "id": r[0],
            "rating": float(r[1]) if r[1] else None,
            "comment": r[2],
            "created_at": r[3].isoformat() if r[3] else None,
            "candidate_name": r[5],
            "given_by": r[10]
        } for r in rows]

        return jsonify({"success": True, "total": len(data), "data": data}), 200

    return inner()


# ==============================
# 4. GET DETAIL FEEDBACK
# ==============================
@feedbacks_bp.route('/feedbacks/<int:feedback_id>', methods=['GET'])
def get_feedback(feedback_id):
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT 
                f.id, f.rating, f.comment, f.created_at,
                c.id, c.name, c.email, c.no_telp, c.domisili, c.status,
                u.username, u.role
            FROM feedbacks f
            JOIN candidates c ON f.candidate_id = c.id
            JOIN users u ON f.given_by = u.id
            WHERE f.id=%s
        """, (feedback_id,))

        r = cur.fetchone()
        cur.close()

        if not r:
            return jsonify({'message': 'Feedback tidak ditemukan'}), 404

        return jsonify({
            "success": True,
            "data": {
                "id": r[0],
                "rating": float(r[1]) if r[1] else None,
                "comment": r[2],
                "created_at": r[3].isoformat() if r[3] else None,
                "candidate": {
                    "id": r[4],
                    "name": r[5],
                    "email": r[6],
                    "telepon": r[7],
                    "domisili": r[8],
                    "status": r[9]
                },
                "given_by": {
                    "name": r[10],
                    "role": r[11]
                }
            }
        }), 200

    return inner()


# ==============================
# 5. UPDATE FEEDBACK
# ==============================
@feedbacks_bp.route('/feedbacks/<int:feedback_id>', methods=['PUT'])
def update_feedback(feedback_id):
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        data = request.get_json()

        rating = data.get('rating')
        comment = data.get('comment', '')

        if rating is None:
            return jsonify({'message': 'Rating wajib'}), 400

        try:
            rating = float(rating)
            if rating < 0 or rating > 5:
                return jsonify({'message': 'Rating 0-5'}), 400
        except:
            return jsonify({'message': 'Rating harus angka'}), 400

        cur = mysql.connection.cursor()

        cur.execute("SELECT candidate_id FROM feedbacks WHERE id=%s", (feedback_id,))
        row = cur.fetchone()

        if not row:
            return jsonify({'message': 'Feedback tidak ditemukan'}), 404

        candidate_id = row[0]

        cur.execute("""
            UPDATE feedbacks 
            SET rating=%s, comment=%s
            WHERE id=%s
        """, (rating, comment, feedback_id))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Edit feedback {candidate_id}', 'feedbacks')

        return jsonify({"success": True, "message": "Updated"}), 200

    return inner()


# ==============================
# 6. DELETE FEEDBACK
# ==============================
@feedbacks_bp.route('/feedbacks/<int:feedback_id>', methods=['DELETE'])
def delete_feedback(feedback_id):
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("SELECT candidate_id FROM feedbacks WHERE id=%s", (feedback_id,))
        row = cur.fetchone()

        if not row:
            return jsonify({'message': 'Feedback tidak ditemukan'}), 404

        candidate_id = row[0]

        cur.execute("DELETE FROM feedbacks WHERE id=%s", (feedback_id,))
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Hapus feedback {candidate_id}', 'feedbacks')

        return jsonify({"success": True}), 200

    return inner()