#!/usr/bin/env python3
import sqlite3, random, datetime

DB_PATH = "/opt/dashboard/analytics.db"
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

c.executescript("""
CREATE TABLE IF NOT EXISTS page_views (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts DATETIME NOT NULL,
    user_id TEXT NOT NULL,
    session_id TEXT NOT NULL,
    page TEXT NOT NULL,
    referrer TEXT,
    device TEXT,
    country TEXT
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts DATETIME NOT NULL,
    user_id TEXT NOT NULL,
    session_id TEXT NOT NULL,
    event TEXT NOT NULL,
    page TEXT,
    value REAL
);
CREATE INDEX IF NOT EXISTS idx_pv_ts ON page_views(ts);
CREATE INDEX IF NOT EXISTS idx_ev_ts ON events(ts);
""")

pages = ["/", "/products", "/pricing", "/signup", "/login", "/dashboard", "/checkout", "/thanks"]
events_t = ["click_btn", "form_submit", "add_to_cart", "checkout_start", "purchase"]
devices = ["desktop", "mobile", "tablet"]
countries = ["CN", "US", "JP", "DE", "SG"]
referrers = ["google", "direct", "wechat", "weibo", "email", ""]

random.seed(42)
now = datetime.datetime.now()
pv_rows, ev_rows = [], []

for day in range(60):
    base = now - datetime.timedelta(days=60 - day)
    daily_users = random.randint(80, 300)
    for _ in range(daily_users):
        uid = "u%04d" % random.randint(1, 2000)
        sid = "s%06d" % random.randint(1, 100000)
        dev = random.choice(devices)
        cty = random.choice(countries)
        ref = random.choice(referrers)
        for step in range(random.randint(1, 5)):
            ts = base + datetime.timedelta(hours=random.randint(0,23), minutes=random.randint(0,59))
            page = pages[min(step, len(pages)-1)] if step < 3 else random.choice(pages)
            pv_rows.append((ts.strftime("%Y-%m-%d %H:%M:%S"), uid, sid, page, ref, dev, cty))
        if random.random() < 0.4:
            for evt in events_t:
                if random.random() < 0.6:
                    ts = base + datetime.timedelta(hours=random.randint(0,23))
                    ev_rows.append((ts.strftime("%Y-%m-%d %H:%M:%S"), uid, sid, evt, random.choice(pages), round(random.uniform(1,500),2)))
                else:
                    break

c.executemany("INSERT INTO page_views(ts,user_id,session_id,page,referrer,device,country) VALUES(?,?,?,?,?,?,?)", pv_rows)
c.executemany("INSERT INTO events(ts,user_id,session_id,event,page,value) VALUES(?,?,?,?,?,?)", ev_rows)
conn.commit()
conn.close()
print("OK page_views:", len(pv_rows))
print("OK events:", len(ev_rows))
