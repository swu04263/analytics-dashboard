#!/usr/bin/env python3
from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3, datetime, json

app = Flask(__name__)
CORS(app)
DB = "/opt/dashboard/analytics.db"

def query(sql, args=()):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def days_ago(n):
    return (datetime.datetime.now() - datetime.timedelta(days=n)).strftime("%Y-%m-%d")

@app.route("/api/kpi")
def kpi():
    days = int(request.args.get("days", 30))
    since = days_ago(days)
    pv   = query("SELECT COUNT(*) c FROM page_views WHERE ts >= ?", (since,))[0]["c"]
    uv   = query("SELECT COUNT(DISTINCT user_id) c FROM page_views WHERE ts >= ?", (since,))[0]["c"]
    sess = query("SELECT COUNT(DISTINCT session_id) c FROM page_views WHERE ts >= ?", (since,))[0]["c"]
    bounce = query("""
        SELECT ROUND(100.0*SUM(CASE WHEN cnt=1 THEN 1 ELSE 0 END)/COUNT(*),1) r
        FROM (SELECT session_id, COUNT(*) cnt FROM page_views WHERE ts >= ? GROUP BY session_id)
    """, (since,))[0]["r"]
    return jsonify(pv=pv, uv=uv, sessions=sess, bounce_rate=bounce)

@app.route("/api/trend")
def trend():
    days = int(request.args.get("days", 30))
    since = days_ago(days)
    rows = query("""
        SELECT DATE(ts) d,
               COUNT(*) pv,
               COUNT(DISTINCT user_id) uv,
               COUNT(DISTINCT session_id) sessions
        FROM page_views WHERE ts >= ?
        GROUP BY DATE(ts) ORDER BY d
    """, (since,))
    return jsonify(rows)

@app.route("/api/funnel")
def funnel():
    days = int(request.args.get("days", 30))
    since = days_ago(days)
    steps = ["click_btn","form_submit","add_to_cart","checkout_start","purchase"]
    result = []
    for s in steps:
        cnt = query("SELECT COUNT(DISTINCT user_id) c FROM events WHERE event=? AND ts >= ?", (s, since))[0]["c"]
        result.append({"step": s, "users": cnt})
    return jsonify(result)

@app.route("/api/pages")
def pages():
    days = int(request.args.get("days", 30))
    since = days_ago(days)
    rows = query("""
        SELECT page, COUNT(*) pv, COUNT(DISTINCT user_id) uv
        FROM page_views WHERE ts >= ?
        GROUP BY page ORDER BY pv DESC LIMIT 10
    """, (since,))
    return jsonify(rows)

@app.route("/api/devices")
def devices():
    days = int(request.args.get("days", 30))
    since = days_ago(days)
    rows = query("""
        SELECT device, COUNT(DISTINCT user_id) uv
        FROM page_views WHERE ts >= ?
        GROUP BY device ORDER BY uv DESC
    """, (since,))
    return jsonify(rows)

@app.route("/api/hourly")
def hourly():
    days = int(request.args.get("days", 7))
    since = days_ago(days)
    rows = query("""
        SELECT CAST(strftime('%H', ts) AS INT) hour,
               CAST(strftime('%w', ts) AS INT) weekday,
               COUNT(*) pv
        FROM page_views WHERE ts >= ?
        GROUP BY hour, weekday
    """, (since,))
    return jsonify(rows)

@app.route("/api/countries")
def countries():
    days = int(request.args.get("days", 30))
    since = days_ago(days)
    rows = query("""
        SELECT country, COUNT(DISTINCT user_id) uv
        FROM page_views WHERE ts >= ?
        GROUP BY country ORDER BY uv DESC
    """, (since,))
    return jsonify(rows)

@app.route("/api/retention")
def retention():
    rows = query("""
        SELECT DATE(first_day) cohort,
               diff day,
               COUNT(DISTINCT user_id) users
        FROM (
            SELECT pv.user_id,
                   DATE(pv.ts) visit_day,
                   first_visits.first_day,
                   CAST(julianday(DATE(pv.ts)) - julianday(first_visits.first_day) AS INT) diff
            FROM page_views pv
            JOIN (SELECT user_id, MIN(DATE(ts)) first_day FROM page_views GROUP BY user_id) first_visits
              ON pv.user_id = first_visits.user_id
            WHERE diff BETWEEN 0 AND 7
        )
        GROUP BY cohort, day
        ORDER BY cohort, day
    """)
    return jsonify(rows)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False)
