import sqlite3,json
from contextlib import closing
from config import DATA
DB=DATA/'database'/'dinesense.sqlite3'

def connect():
    con=sqlite3.connect(DB);con.row_factory=sqlite3.Row
    con.execute('CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, review TEXT NOT NULL, result TEXT NOT NULL)');return con

def save(review,result):
    with closing(connect()) as con, con:con.execute('INSERT INTO reviews(review,result) VALUES (?,?)',(review,json.dumps(result)))

def history():
    with closing(connect()) as con:return [dict(id=r['id'],created=r['created'],review=r['review'],result=json.loads(r['result'])) for r in con.execute('SELECT * FROM reviews ORDER BY id DESC')]

def clear():
    with closing(connect()) as con, con:con.execute('DELETE FROM reviews')
