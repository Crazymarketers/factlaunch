"""Initial posts are logged once: after advancing the cursor, round 1 must not re-fetch them."""
import os, sqlite3, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
os.environ['MIROFISH_ENV_FILE'] = os.path.join(os.path.dirname(__file__), '..', 'dev-classic', 'classic-dev.env')
import run_parallel_simulation as rps


def test_cursor_skips_initial_posts(tmp_path):
    db = str(tmp_path / 'reddit_simulation.db')
    con = sqlite3.connect(db)
    con.execute('CREATE TABLE trace (user_id INTEGER, action TEXT, info TEXT, created_at TEXT)')
    con.execute('CREATE TABLE post (post_id INTEGER PRIMARY KEY, user_id INTEGER, content TEXT)')
    for i in range(3):
        con.execute("INSERT INTO trace VALUES (?, 'create_post', '{\"content\": \"seed\"}', '')", (i,))
    con.commit()
    names = {0: 'A', 1: 'B', 2: 'C'}
    _, cursor = rps.fetch_new_actions_from_db(db, 0, names)          # what the fix does after initial posts
    con.execute("INSERT INTO trace VALUES (1, 'refresh', '{}', '')"); con.commit()
    actions, _ = rps.fetch_new_actions_from_db(db, cursor, names)    # round 1
    assert [a.get('action_type') for a in actions if a.get('action_type') == 'CREATE_POST'] == []


def test_fix_present_in_both_platforms():
    src = open(os.path.join(os.path.dirname(__file__), '..', 'scripts', 'run_parallel_simulation.py')).read()
    assert src.count('_, last_rowid = fetch_new_actions_from_db(db_path, last_rowid, agent_names)') == 2
