
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from datetime import date, timedelta
app=Flask(__name__); app.secret_key="agilesprint-demo"
DB=Path(__file__).with_name("agilesprint.db")
def connect():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
 with connect() as c:
  c.executescript("""
  CREATE TABLE IF NOT EXISTS sprints(id INTEGER PRIMARY KEY,name TEXT,start TEXT,end TEXT,goal TEXT);
  CREATE TABLE IF NOT EXISTS stories(id INTEGER PRIMARY KEY,sprint_id INTEGER,title TEXT,role TEXT,want TEXT,benefit TEXT,points INTEGER,status TEXT DEFAULT 'Backlog');
  CREATE TABLE IF NOT EXISTS criteria(id INTEGER PRIMARY KEY,story_id INTEGER,description TEXT,done INTEGER DEFAULT 0);
  CREATE TABLE IF NOT EXISTS tests(id INTEGER PRIMARY KEY,story_id INTEGER,title TEXT,steps TEXT,expected TEXT,actual TEXT DEFAULT '',result TEXT DEFAULT 'Not Run');
  CREATE TABLE IF NOT EXISTS meetings(id INTEGER PRIMARY KEY,sprint_id INTEGER,kind TEXT,day TEXT,notes TEXT);
  CREATE TABLE IF NOT EXISTS dod(id INTEGER PRIMARY KEY,sprint_id INTEGER,item TEXT,done INTEGER DEFAULT 0);
  """)
  if not c.execute("SELECT COUNT(*) FROM sprints").fetchone()[0]:
   d=date.today(); sid=c.execute("INSERT INTO sprints(name,start,end,goal) VALUES(?,?,?,?)",("Sprint 1",d.isoformat(),(d+timedelta(days=13)).isoformat(),"Deliver a tested user login experience")).lastrowid
   st=c.execute("INSERT INTO stories(sprint_id,title,role,want,benefit,points,status) VALUES(?,?,?,?,?,?,?)",(sid,"User Login","registered user","log in securely","I can access my account",3,"In Progress")).lastrowid
   for x in ["Login fields are visible","Valid credentials allow login","Invalid credentials show an error","Password is masked"]: c.execute("INSERT INTO criteria(story_id,description) VALUES(?,?)",(st,x))
   c.execute("INSERT INTO tests(story_id,title,steps,expected) VALUES(?,?,?,?)",(st,"Valid login","Enter valid email and password; click Login","User reaches account dashboard"))
   for x in ["Acceptance criteria verified","All test cases executed","No critical/high defects remain open","Code reviewed","Product Owner accepts story"]: c.execute("INSERT INTO dod(sprint_id,item) VALUES(?,?)",(sid,x))
@app.route("/")
def home():
 with connect() as c:
  s=c.execute("SELECT * FROM sprints ORDER BY id DESC LIMIT 1").fetchone()
  stories=c.execute("SELECT * FROM stories WHERE sprint_id=?",(s["id"],)).fetchall() if s else []
  tests=c.execute("SELECT COUNT(*) FROM tests t JOIN stories st ON st.id=t.story_id WHERE st.sprint_id=?",(s["id"],)).fetchone()[0] if s else 0
  passed=c.execute("SELECT COUNT(*) FROM tests t JOIN stories st ON st.id=t.story_id WHERE st.sprint_id=? AND t.result='Pass'",(s["id"],)).fetchone()[0] if s else 0
 return render_template("home.html",s=s,stories=stories,tests=tests,passed=passed)
@app.route("/sprints",methods=["GET","POST"])
def sprints():
 if request.method=="POST":
  try:
   n=request.form["name"].strip(); d=date.fromisoformat(request.form["start"]); g=request.form["goal"].strip()
   if not n or not g: raise ValueError()
   with connect() as c: c.execute("INSERT INTO sprints(name,start,end,goal) VALUES(?,?,?,?)",(n,d.isoformat(),(d+timedelta(days=13)).isoformat(),g))
   flash("14-day sprint created.","success")
  except: flash("Enter a sprint name, valid start date and goal.","danger")
  return redirect(url_for("sprints"))
 with connect() as c: rows=c.execute("SELECT * FROM sprints ORDER BY id DESC").fetchall()
 return render_template("sprints.html",rows=rows,today=date.today().isoformat())
@app.route("/stories",methods=["GET","POST"])
def stories():
 if request.method=="POST":
  try:
   with connect() as c: c.execute("INSERT INTO stories(sprint_id,title,role,want,benefit,points) VALUES(?,?,?,?,?,?)",(request.form["sprint"],request.form["title"].strip(),request.form["role"].strip(),request.form["want"].strip(),request.form["benefit"].strip(),max(1,int(request.form["points"]))))
   flash("User story saved.","success")
  except: flash("Please complete all fields and use a valid point value.","danger")
  return redirect(url_for("stories"))
 with connect() as c:
  ss=c.execute("SELECT * FROM sprints ORDER BY id DESC").fetchall()
  rows=c.execute("SELECT st.*,sp.name sprint FROM stories st JOIN sprints sp ON sp.id=st.sprint_id ORDER BY st.id DESC").fetchall()
 return render_template("stories.html",ss=ss,rows=rows)
@app.route("/story/<int:i>",methods=["GET","POST"])
def story(i):
 with connect() as c:
  st=c.execute("SELECT * FROM stories WHERE id=?",(i,)).fetchone()
  if not st:return "Story not found",404
  if request.method=="POST":
   a=request.form["action"]
   if a=="criterion":
    x=request.form["description"].strip()
    if x:c.execute("INSERT INTO criteria(story_id,description) VALUES(?,?)",(i,x))
   elif a=="test":
    x=[request.form[k].strip() for k in ["title","steps","expected"]]
    if all(x):c.execute("INSERT INTO tests(story_id,title,steps,expected) VALUES(?,?,?,?)",(i,*x))
    else:flash("Complete test case fields.","danger")
   elif a=="status":
    if request.form["status"] in ["Backlog","Ready","In Progress","In Testing","Done","Blocked"]:c.execute("UPDATE stories SET status=? WHERE id=?",(request.form["status"],i))
   elif a=="toggle":c.execute("UPDATE criteria SET done=1-done WHERE id=? AND story_id=?",(request.form["id"],i))
   elif a=="execute":
    if request.form["result"] in ["Not Run","Pass","Fail","Blocked"]:c.execute("UPDATE tests SET result=?,actual=? WHERE id=? AND story_id=?",(request.form["result"],request.form["actual"],request.form["id"],i))
   return redirect(url_for("story",i=i))
  cs=c.execute("SELECT * FROM criteria WHERE story_id=?",(i,)).fetchall()
  ts=c.execute("SELECT * FROM tests WHERE story_id=?",(i,)).fetchall()
 return render_template("story.html",st=st,cs=cs,ts=ts)
@app.route("/meetings",methods=["GET","POST"])
def meetings():
 if request.method=="POST":
  with connect() as c:c.execute("INSERT INTO meetings(sprint_id,kind,day,notes) VALUES(?,?,?,?)",(request.form["sprint"],request.form["kind"],request.form["day"],request.form["notes"]))
  flash("Scrum ceremony recorded.","success");return redirect(url_for("meetings"))
 with connect() as c:
  ss=c.execute("SELECT * FROM sprints ORDER BY id DESC").fetchall()
  rows=c.execute("SELECT m.*,s.name sprint FROM meetings m JOIN sprints s ON s.id=m.sprint_id ORDER BY day DESC").fetchall()
 return render_template("meetings.html",ss=ss,rows=rows,today=date.today().isoformat())
@app.route("/dod",methods=["GET","POST"])
def dod():
 with connect() as c:
  s=c.execute("SELECT * FROM sprints ORDER BY id DESC LIMIT 1").fetchone()
  if not s:return redirect(url_for("sprints"))
  if request.method=="POST":
   if request.form["action"]=="add":
    x=request.form["item"].strip()
    if x:c.execute("INSERT INTO dod(sprint_id,item) VALUES(?,?)",(s["id"],x))
   else:c.execute("UPDATE dod SET done=1-done WHERE id=? AND sprint_id=?",(request.form["id"],s["id"]))
   return redirect(url_for("dod"))
  items=c.execute("SELECT * FROM dod WHERE sprint_id=?",(s["id"],)).fetchall()
 return render_template("dod.html",s=s,items=items)
@app.route("/report")
def report():
 with connect() as c:
  s=c.execute("SELECT * FROM sprints ORDER BY id DESC LIMIT 1").fetchone()
  stories=c.execute("SELECT * FROM stories WHERE sprint_id=?",(s["id"],)).fetchall() if s else []
  tests=c.execute("SELECT t.*,st.title story FROM tests t JOIN stories st ON st.id=t.story_id WHERE st.sprint_id=?",(s["id"],)).fetchall() if s else []
  items=c.execute("SELECT * FROM dod WHERE sprint_id=?",(s["id"],)).fetchall() if s else []
 return render_template("report.html",s=s,stories=stories,tests=tests,items=items)
if __name__=="__main__":init();app.run(debug=True)
