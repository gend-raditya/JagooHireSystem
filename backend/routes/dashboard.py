from flask import Blueprint, jsonify
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)

mysql = None
token_required = None


def init_dashboard(mysql_instance, token_func):
    global mysql, token_required
    mysql = mysql_instance
    token_required = token_func


# ==============================
# MAIN DASHBOARD
# ==============================
@dashboard_bp.route('/dashboard', methods=['GET'])
def dashboard():

    @token_required
    def inner(current_user):

        cur = mysql.connection.cursor()

        # ======================
        # REQUESTS
        # ======================
        cur.execute("""
            SELECT
                id,
                role,
                quantity,
                company_name,
                max_salary
            FROM requests
        """)

        request_columns = [d[0] for d in cur.description]

        requests = [
            dict(zip(request_columns, row))
            for row in cur.fetchall()
        ]

        # ======================
        # APTITUDE PHASE
        # ======================
        cur.execute("""
            SELECT
                a.request_candidate_id,

                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,

                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level,

                a.test_date,
                a.must_have_skill,
                a.motivation,
                a.aptitude_score,
                a.continue_next,
                a.notes,

                a.created_at AS test_created_at

            FROM aptitude_tests a

            JOIN request_candidates rc
            ON a.request_candidate_id = rc.id

            JOIN candidates c
            ON rc.candidate_id = c.id

            JOIN requests r
            ON rc.request_id = r.id

            ORDER BY a.created_at DESC
        """)

        aptitude_columns = [d[0] for d in cur.description]

        aptitude_phase = [
            dict(zip(aptitude_columns, row))
            for row in cur.fetchall()
        ]

        # ======================
        # TECHNICAL PHASE
        # ======================
        cur.execute("""
            SELECT
                t.request_candidate_id,

                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,

                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level,

                t.test_date,
                t.domain12_score,
                t.stack_eval,
                t.portfolio_eval,
                t.continue_next,
                t.notes,

                t.created_at AS test_created_at

            FROM technical_tests t

            JOIN request_candidates rc
            ON t.request_candidate_id = rc.id

            JOIN candidates c
            ON rc.candidate_id = c.id

            JOIN requests r
            ON rc.request_id = r.id

            ORDER BY t.created_at DESC
        """)

        technical_columns = [d[0] for d in cur.description]

        technical_phase = [
            dict(zip(technical_columns, row))
            for row in cur.fetchall()
        ]

        # ======================
        # PROFESSIONAL PHASE
        # ======================
        cur.execute("""
            SELECT
                p.request_candidate_id,

                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,

                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level,

                p.test_date,
                p.final_result,
                p.notes,

                p.created_at AS test_created_at

            FROM professional_tests p

            JOIN request_candidates rc
            ON p.request_candidate_id = rc.id

            JOIN candidates c
            ON rc.candidate_id = c.id

            JOIN requests r
            ON rc.request_id = r.id

            ORDER BY p.created_at DESC
        """)

        professional_columns = [d[0] for d in cur.description]

        professional_phase = [
            dict(zip(professional_columns, row))
            for row in cur.fetchall()
        ]

        # ======================
        # SCHEDULE
        # ======================
        cur.execute("""
            SELECT
                rc.id AS request_candidate_id,
                c.name AS candidate_name,
                'Aptitude' AS stage,
                a.test_date AS schedule_datetime

            FROM aptitude_tests a

            JOIN request_candidates rc
            ON a.request_candidate_id = rc.id

            JOIN candidates c
            ON rc.candidate_id = c.id

            WHERE a.test_date IS NOT NULL

            UNION ALL

            SELECT
                rc.id AS request_candidate_id,
                c.name AS candidate_name,
                'Technical' AS stage,
                t.test_date AS schedule_datetime

            FROM technical_tests t

            JOIN request_candidates rc
            ON t.request_candidate_id = rc.id

            JOIN candidates c
            ON rc.candidate_id = c.id

            WHERE t.test_date IS NOT NULL

            UNION ALL

            SELECT
                rc.id AS request_candidate_id,
                c.name AS candidate_name,
                'Professional' AS stage,
                p.test_date AS schedule_datetime

            FROM professional_tests p

            JOIN request_candidates rc
            ON p.request_candidate_id = rc.id

            JOIN candidates c
            ON rc.candidate_id = c.id

            WHERE p.test_date IS NOT NULL
        """)

        schedule_columns = [d[0] for d in cur.description]

        todays_schedule = [
            dict(zip(schedule_columns, row))
            for row in cur.fetchall()
        ]

        # ======================
        # NOTIFICATIONS
        # ======================
        cur.execute("""
            SELECT
                id,
                title,
                message,
                created_at
            FROM notifications
            ORDER BY created_at DESC
            LIMIT 10
        """)

        notif_columns = [d[0] for d in cur.description]

        notifications = [
            dict(zip(notif_columns, row))
            for row in cur.fetchall()
        ]

        cur.close()

        return jsonify({
            "requests": requests,
            "aptitude_phase": aptitude_phase,
            "technical_phase": technical_phase,
            "professional_phase": professional_phase,
            "todays_schedule": todays_schedule,
            "notifications": notifications
        })

    return inner()