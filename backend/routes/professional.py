from flask import Blueprint, request, jsonify

professional_bp = Blueprint('professional_tests', __name__)

# dependency
mysql = None
token_required = None
role_required = None
log_action = None


def init_professional(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# ==============================
# Professional Overview
# ==============================
@professional_bp.route('/professional_tests/overview', methods=['GET'])
def get_professional_overview():
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        # PENDING
        cur.execute(""" 
            SELECT 
                rc.id AS request_candidate_id,
                rc.request_id,
                rc.candidate_id,
                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,
                c.status AS candidate_status,
                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level,
                a.aptitude_score,
                t.domain12_score AS technical_score,
                t.continue_next,
                p.test_date,
                p.programming_fundamentals,
                p.id AS professional_test_id
            FROM request_candidates rc
            JOIN candidates c ON rc.candidate_id = c.id
            JOIN requests r ON rc.request_id = r.id
            JOIN aptitude_tests a ON a.request_candidate_id = rc.id
            JOIN technical_tests t ON t.request_candidate_id = rc.id
            LEFT JOIN professional_tests p ON p.request_candidate_id = rc.id
            WHERE p.programming_fundamentals IS NULL
                AND t.continue_next = 'ya'
            ORDER BY rc.id DESC
        """)
        pending = [dict(zip([d[0] for d in cur.description], row)) for row in cur.fetchall()]

        # DONE
        cur.execute("""
            SELECT
                p.id AS professional_test_id,
                p.request_candidate_id,
                p.test_date,
                p.aptitude_score,
                p.programming_fundamentals,
                p.software_engineering,
                p.portfolio_eval,
                p.communication,
                p.adaptability,
                p.discipline,
                p.commitment,
                p.final_result,
                p.notes,
                p.created_at,
                rc.id AS rc_id,
                c.name AS candidate_name,
                r.role AS requested_role,
                t.domain12_score AS technical_score
            FROM professional_tests p
            JOIN request_candidates rc ON p.request_candidate_id = rc.id
            JOIN candidates c ON rc.candidate_id = c.id
            JOIN requests r ON rc.request_id = r.id
            LEFT JOIN technical_tests t ON t.request_candidate_id = rc.id
            WHERE p.final_result IS NOT NULL
            ORDER BY p.created_at DESC
        """)
        done = [dict(zip([d[0] for d in cur.description], row)) for row in cur.fetchall()]

        cur.close()

        return jsonify({
            "pending_professional": pending,
            "done_professional": done
        }), 200

    return inner()

# ==============================
# Professional SCHEDULE
# ==============================

@professional_bp.route('/professional_tests/schedule', methods=['PATCH'])
def schedule_professional_test():
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        data = request.json or {}
        rc_id = data.get('request_candidate_id')
        test_date = data.get('test_date')

        if not rc_id or not test_date:
            return jsonify({"message": "request_candidate_id and test_date required"}), 400

        cur = mysql.connection.cursor()

        cur.execute("SELECT id FROM professional_tests WHERE request_candidate_id=%s", (rc_id,))
        exists = cur.fetchone()

        if exists:
            cur.execute("""
                UPDATE professional_tests
                SET test_date = %s
                WHERE request_candidate_id = %s
            """, (test_date, rc_id))
        else:
            cur.execute("""
                INSERT INTO professional_tests (request_candidate_id, test_date, created_at)
                VALUES (%s, %s, NOW())
            """, (rc_id, test_date))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Atur jadwal, request kandidat id : {rc_id}', 'professional tests')

        return jsonify({"message": "Schedule saved successfully"}), 200

    return inner()

# ==============================
# Professional Insert/Update
# ==============================

@professional_bp.route('/professional_tests', methods=['POST'])
def add_professional_test():
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        data = request.json or {}
        rc_id = data.get('request_candidate_id')

        if not rc_id:
            return jsonify({"message": "request_candidate_id required"}), 400

        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT aptitude_score
            FROM aptitude_tests
            WHERE request_candidate_id = %s
            ORDER BY id DESC
            LIMIT 1
        """, (rc_id,))
        aptitude_row = cur.fetchone()
        aptitude_score = aptitude_row[0] if aptitude_row else None

        # ambil data
        test_date = data.get('test_date')
        programming_fundamentals = data.get('programming_fundamentals')
        software_engineering = data.get('software_engineering')
        portfolio_eval = data.get('portfolio_eval')
        communication = data.get('communication')
        adaptability = data.get('adaptability')
        discipline = data.get('discipline')
        commitment = data.get('commitment')
        final_result = data.get('final_result')
        notes = data.get('notes')

        cur.execute("SELECT id FROM professional_tests WHERE request_candidate_id=%s", (rc_id,))
        exists = cur.fetchone()

        if exists:
            cur.execute("""
                UPDATE professional_tests SET
                    test_date=%s,
                    aptitude_score=%s,
                    programming_fundamentals=%s,
                    software_engineering=%s,
                    portfolio_eval=%s,
                    communication=%s,
                    adaptability=%s,
                    discipline=%s,
                    commitment=%s,
                    final_result=%s,
                    notes=%s,
                    created_at=NOW()
                WHERE request_candidate_id=%s
            """, (
                test_date, aptitude_score, programming_fundamentals,
                software_engineering, portfolio_eval, communication,
                adaptability, discipline, commitment,
                final_result, notes, rc_id
            ))
        else:
            cur.execute("""
                INSERT INTO professional_tests (
                    request_candidate_id, test_date, aptitude_score,
                    programming_fundamentals, software_engineering, portfolio_eval,
                    communication, adaptability, discipline, commitment,
                    final_result, notes, created_at
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW())
            """, (
                rc_id, test_date, aptitude_score,
                programming_fundamentals, software_engineering, portfolio_eval,
                communication, adaptability, discipline, commitment,
                final_result, notes
            ))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Penilaian, request kandidat id : {rc_id}', 'professional tests')

        return jsonify({"message": "Professional test saved successfully"}), 201

    return inner()

# ==============================
# Professional Detail
# ==============================

@professional_bp.route('/professional_tests/<int:rc_id>', methods=['GET'])
def get_professional_test_detail(rc_id):
    @token_required
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT * FROM professional_tests
            WHERE request_candidate_id=%s
            LIMIT 1
        """, (rc_id,))

        row = cur.fetchone()
        cur.close()

        if not row:
            return jsonify({})

        return jsonify({"data": row})

    return inner()

# ==============================
# Professional Delete
# ==============================

@professional_bp.route('/professional_tests/<int:test_id>', methods=['DELETE'])
def delete_professional_test(test_id):
    @token_required
    @role_required(['Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("DELETE FROM professional_tests WHERE id=%s", (test_id,))
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Hapus data id : {test_id}', 'professional tests')

        return jsonify({"message": "Deleted successfully"}), 200

    return inner()