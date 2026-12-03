"""Flask JSON API and static frontend for FlowTwin. See README for setup."""
import csv
import hashlib
import io
import json
import os
import re
import secrets
from datetime import date,datetime,timedelta,timezone
from functools import wraps
from pathlib import Path
import click
from flask import Flask,g,jsonify,request,session,send_from_directory,Response
from sqlalchemy import create_engine,event,select,func,Column,Integer,String,Float,Text,Boolean,Date,DateTime,ForeignKey,UniqueConstraint
from sqlalchemy.orm import declarative_base,sessionmaker
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash,check_password_hash
from werkzeug.exceptions import HTTPException
from simulation import DEFAULTS,validate,run

Base=declarative_base()
def now(): return datetime.now(timezone.utc).replace(tzinfo=None)
class User(Base):
    __tablename__='users'
    id=Column(Integer,primary_key=True)
    name=Column(String(80),nullable=False)
    email=Column(String(254),unique=True,nullable=False)
    password=Column(String(255),nullable=False)
    role=Column(String(20),default='student',nullable=False)
    department=Column(String(80),default='')
    created=Column(DateTime,default=now)
class Scenario(Base):
    __tablename__='scenarios'
    id=Column(Integer,primary_key=True)
    user_id=Column(Integer,ForeignKey('users.id'),nullable=False,index=True)
    name=Column(String(100),nullable=False)
    settings=Column(Text,nullable=False)
    result=Column(Text,nullable=False)
    created=Column(DateTime,default=now)
class Meal(Base):
    __tablename__='meals'
    id=Column(Integer,primary_key=True)
    day=Column(Date,nullable=False)
    period=Column(String(20),nullable=False)
    menu=Column(String(600),nullable=False)
    expected=Column(Integer,nullable=False)
    prepared=Column(Integer,nullable=False)
    prepared_kg=Column(Float,default=0,nullable=False)
    actual_served=Column(Integer,default=0,nullable=False)
    leftover_kg=Column(Float,default=0,nullable=False)
    plate_waste_kg=Column(Float,default=0,nullable=False)
    occupied=Column(Integer,default=0,nullable=False)
    queue=Column(Integer,default=0,nullable=False)
    status=Column(String(20),default='planned',nullable=False)
    notes=Column(String(500),default='')
    updated=Column(DateTime,default=now,onupdate=now)
    __table_args__=(UniqueConstraint('day','period',name='uq_meal_day_period'),)
class RSVP(Base):
    __tablename__='attendance'
    id=Column(Integer,primary_key=True)
    user_id=Column(Integer,ForeignKey('users.id'),nullable=False)
    meal_id=Column(Integer,ForeignKey('meals.id',ondelete='CASCADE'),nullable=False)
    attending=Column(Boolean,nullable=False)
    __table_args__=(UniqueConstraint('user_id','meal_id',name='uq_attendance'),)
class Feedback(Base):
    __tablename__='feedback'
    id=Column(Integer,primary_key=True)
    user_id=Column(Integer,ForeignKey('users.id'),nullable=False)
    category=Column(String(30),nullable=False)
    message=Column(String(1000),nullable=False)
    resolved=Column(Boolean,default=False,nullable=False)
    created=Column(DateTime,default=now)
class Limit(Base):
    __tablename__='rate_limits'
    key=Column(String(64),primary_key=True)
    count=Column(Integer,nullable=False,default=0)
    reset=Column(DateTime,nullable=False)
class ApiError(Exception):
    def __init__(self,message,status=400):self.message,self.status=message,status

def create_app(database_url=None,testing=False):
    app=Flask(__name__,static_folder='static')
    prod=os.getenv('APP_ENV')=='production'
    secret=os.getenv('SECRET_KEY')
    if prod and (not secret or len(secret)<32):raise RuntimeError('Set a SECRET_KEY of at least 32 characters.')
    # Persist a local-only session key. Never bundle this runtime directory.
    if not secret:
        folder=Path(__file__).parent/'instance';folder.mkdir(exist_ok=True)
        path=folder/'session.key'
        if not path.exists():path.write_text(secrets.token_hex(32))
        secret=path.read_text().strip()
    app.config.update(SECRET_KEY=secret,TESTING=testing,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SECURE=prod,
        SESSION_COOKIE_SAMESITE='Lax',PERMANENT_SESSION_LIFETIME=timedelta(hours=12),MAX_CONTENT_LENGTH=100000)
    url=database_url or os.getenv('DATABASE_URL') or 'sqlite:///'+str(Path(__file__).with_name('flowtwin.db'))
    if prod and not (database_url or os.getenv('DATABASE_URL')):raise RuntimeError('Set a persistent PostgreSQL DATABASE_URL.')
    if url.startswith(('postgresql://','postgres://')):url=re.sub(r'^postgres(?:ql)?://','postgresql+psycopg://',url)
    engine=create_engine(url,pool_pre_ping=True,connect_args={'check_same_thread':False} if url.startswith('sqlite:') else {})
    if engine.dialect.name=='sqlite':
        @event.listens_for(engine,'connect')
        def sqlite(conn,rec):conn.execute('PRAGMA foreign_keys=ON');conn.execute('PRAGMA busy_timeout=10000')
    Session=sessionmaker(bind=engine,expire_on_commit=False)
    app.extensions.update(engine=engine,Session=Session)
    @app.before_request
    def prepare():
        g.db=Session()
        if request.path.startswith('/api/') and request.method in ['POST','PATCH','DELETE']:
            token=session.get('csrf','')
            if not token or not secrets.compare_digest(token,request.headers.get('X-CSRF-Token','')):raise ApiError('Refresh the page and try again. Your security token expired.',403)
    @app.teardown_request
    def teardown(exc):
        if hasattr(g,'db'):g.db.rollback();g.db.close()
    @app.after_request
    def security(r):
        r.headers.update({'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'same-origin',
            'Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"})
        if request.path.startswith('/api/'):r.headers['Cache-Control']='no-store'
        if prod:r.headers['Strict-Transport-Security']='max-age=31536000'
        return r
    @app.errorhandler(ApiError)
    def err(e):return jsonify(error=e.message),e.status
    @app.errorhandler(HTTPException)
    def http(e):return jsonify(error=e.description),e.code
    @app.errorhandler(Exception)
    def unexpected(e):
        app.logger.exception('Request failed')
        return jsonify(error='Something went wrong. Please retry.'),500
    def data():
        d=request.get_json(silent=True)
        if not isinstance(d,dict):raise ApiError('Send a JSON object.')
        return d
    def txt(d,k,lo=0,hi=100):
        s=d.get(k,'')
        if not isinstance(s,str) or not lo<=len(s.strip())<=hi:raise ApiError(f'{k.replace("_"," ").title()} must contain {lo}–{hi} characters.')
        return s.strip()
    def num(d,k,lo,hi,integer=True):
        n=d.get(k,0)
        if isinstance(n,bool) or not isinstance(n,(int,float)) or not lo<=n<=hi or (integer and int(n)!=n):raise ApiError(f'{k.replace("_"," ").title()} must be between {lo} and {hi}.')
        return int(n) if integer else float(n)
    def public(u):return dict(id=u.id,name=u.name,email=u.email,role=u.role,department=u.department)
    def auth(manager=False):
        def decorate(fn):
            @wraps(fn)
            def inner(*a,**kw):
                g.user=g.db.get(User,session['uid']) if session.get('uid') else None
                if not g.user:raise ApiError('Please sign in to continue.',401)
                if manager and g.user.role!='manager':raise ApiError('This action requires a mess manager.',403)
                return fn(*a,**kw)
            return inner
        return decorate
    def throttle(scope,limit):
        key=hashlib.sha256(f'{scope}:{request.remote_addr}'.encode()).hexdigest();current=now()
        if engine.dialect.name=='postgresql':from sqlalchemy.dialects.postgresql import insert
        else:from sqlalchemy.dialects.sqlite import insert
        g.db.execute(insert(Limit).values(key=key,count=0,reset=current+timedelta(minutes=15)).on_conflict_do_nothing(index_elements=['key']))
        # Atomic increment; protects multi-worker counters, including SQLite.
        from sqlalchemy import update,case
        count=g.db.scalar(update(Limit).where(Limit.key==key).values(count=case((Limit.reset<=current,1),else_=Limit.count+1),reset=case((Limit.reset<=current,current+timedelta(minutes=15)),else_=Limit.reset)).returning(Limit.count))
        g.db.commit()
        if count>limit:raise ApiError('Too many requests. Try again in 15 minutes.',429)
    @app.get('/api/health')
    def health():g.db.execute(select(1));return jsonify(status='ok',database=engine.dialect.name)
    @app.get('/api/session')
    def session_info():
        session.setdefault('csrf',secrets.token_hex(32))
        u=g.db.get(User,session['uid']) if session.get('uid') else None
        return jsonify(user=public(u) if u else None,csrf=session['csrf'],defaults=DEFAULTS)
    @app.post('/api/register')
    def register():
        throttle('register',12);d=data();email=txt(d,'email',5,254).lower()
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):raise ApiError('Enter a valid email address.')
        u=User(name=txt(d,'name',2,80),email=email,password=generate_password_hash(txt(d,'password',10,128)),department=txt(d,'department',0,80),role='student')
        g.db.add(u)
        try:g.db.commit()
        except IntegrityError:g.db.rollback();raise ApiError('This email is already registered.',409)
        session.clear();session.update(uid=u.id,csrf=secrets.token_hex(32),permanent=True)
        return jsonify(user=public(u),csrf=session['csrf']),201
    @app.post('/api/login')
    def login():
        throttle('login',25);d=data();email=txt(d,'email',1,254).lower();password=txt(d,'password',1,128)
        u=g.db.scalar(select(User).where(User.email==email))
        hashed=u.password if u else generate_password_hash('dummy-password-value')
        if not check_password_hash(hashed,password) or not u:raise ApiError('Email or password is incorrect.',401)
        session.clear();session.update(uid=u.id,csrf=secrets.token_hex(32),permanent=True)
        return jsonify(user=public(u),csrf=session['csrf'])
    @app.post('/api/logout')
    def logout():session.clear();return jsonify(ok=True)
    @app.patch('/api/profile')
    @auth()
    def profile():
        d=data();g.user.name=txt(d,'name',2,80);g.user.department=txt(d,'department',0,80);g.db.commit();return jsonify(user=public(g.user))
    @app.post('/api/password')
    @auth()
    def password():
        throttle('password',10);d=data()
        if not check_password_hash(g.user.password,txt(d,'current_password',1,128)):raise ApiError('Current password is incorrect.',403)
        g.user.password=generate_password_hash(txt(d,'new_password',10,128));g.db.commit();return jsonify(ok=True)
    @app.post('/api/simulate')
    def simulate():
        throttle('simulate',120)
        try:return jsonify(run(data()))
        except ValueError as e:raise ApiError(str(e))
    def scenario_dict(s):return dict(id=s.id,name=s.name,settings=json.loads(s.settings),result=json.loads(s.result),created=s.created.isoformat())
    @app.get('/api/scenarios')
    @auth()
    def scenarios():return jsonify(scenarios=[scenario_dict(s) for s in g.db.scalars(select(Scenario).where(Scenario.user_id==g.user.id).order_by(Scenario.created.desc()).limit(100))])
    def owned(sid):
        s=g.db.get(Scenario,sid)
        if not s or s.user_id!=g.user.id:raise ApiError('Scenario not found.',404)
        return s
    def locked_meal(mid):
        # Serialize staff edits, deletion and attendance on the same meal.
        if engine.dialect.name=='sqlite':
            g.db.rollback();g.db.connection().exec_driver_sql('BEGIN IMMEDIATE')
        m=g.db.scalar(select(Meal).where(Meal.id==mid).with_for_update())
        if not m:raise ApiError('Meal not found.',404)
        return m
    def fill_scenario(s,d):
        s.name=txt(d,'name',2,100)
        try:r=run(d.get('settings',{}))
        except ValueError as e:raise ApiError(str(e))
        s.settings=json.dumps(r['settings']);s.result=json.dumps(r)
    @app.post('/api/scenarios')
    @auth()
    def add_scenario():
        if g.db.scalar(select(func.count()).select_from(Scenario).where(Scenario.user_id==g.user.id))>=100:raise ApiError('Keep up to 100 scenarios. Delete one before saving another.',409)
        s=Scenario(user_id=g.user.id);fill_scenario(s,data());g.db.add(s);g.db.commit();return jsonify(scenario=scenario_dict(s)),201
    @app.patch('/api/scenarios/<int:sid>')
    @auth()
    def edit_scenario(sid):s=owned(sid);fill_scenario(s,data());g.db.commit();return jsonify(scenario=scenario_dict(s))
    @app.delete('/api/scenarios/<int:sid>')
    @auth()
    def delete_scenario(sid):g.db.delete(owned(sid));g.db.commit();return jsonify(ok=True)
    @app.get('/api/scenarios/<int:sid>/export')
    @auth()
    def export_scenario(sid):
        s=owned(sid);r=json.loads(s.result);out=io.StringIO();writer=csv.writer(out)
        class SafeWriter:
            def writerow(self,row):writer.writerow(["'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v for v in row])
        w=SafeWriter();w.writerow(['FlowTwin simulation estimate',s.name]);w.writerow(['Metric','Value'])
        for k,v in r['summary'].items():w.writerow([k,v])
        w.writerow([]);w.writerow(['Assumptions'])
        for a in r['assumptions']:w.writerow([a])
        w.writerow([]);w.writerow(['Time (minutes)','Serving queue','Seat queue','Occupied seats'])
        for p in r['timeline']:w.writerow([p['time'],p['queue'],p['seat_queue'],p['occupied']])
        return Response(out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':f'attachment; filename="flowtwin-scenario-{sid}.csv"'})
    def meal_dict(m):
        yes=g.db.scalar(select(func.count()).select_from(RSVP).where(RSVP.meal_id==m.id,RSVP.attending==True))
        r=g.db.scalar(select(RSVP).where(RSVP.meal_id==m.id,RSVP.user_id==session.get('uid',-1)))
        return dict(id=m.id,day=m.day.isoformat(),period=m.period,menu=m.menu,expected=m.expected,prepared=m.prepared,prepared_kg=m.prepared_kg,
          actual_served=m.actual_served,leftover_kg=m.leftover_kg,plate_waste_kg=m.plate_waste_kg,occupied=m.occupied,queue=m.queue,
          status=m.status,notes=m.notes,updated=m.updated.isoformat()+'Z',confirmations=yes,attending=r.attending if r else None,
          recorded_waste_kg=round(m.leftover_kg+m.plate_waste_kg,2))
    @app.get('/api/meals')
    @auth()
    def meals():
        q=select(Meal)
        if request.args.get('day'):
            try:day=date.fromisoformat(request.args['day'])
            except ValueError:raise ApiError('Choose a valid date.')
            q=q.where(Meal.day==day)
        if request.args.get('period'):q=q.where(Meal.period==request.args['period'])
        return jsonify(meals=[meal_dict(m) for m in g.db.scalars(q.order_by(Meal.day.desc(),Meal.id.desc()).limit(200))])
    def fill_meal(m,d):
        try:m.day=date.fromisoformat(d.get('day',''))
        except (ValueError,TypeError):raise ApiError('Choose a valid meal date.')
        m.period=txt(d,'period',1,20);m.status=txt(d,'status',1,20)
        if m.period not in ['Breakfast','Lunch','Dinner'] or m.status not in ['planned','serving','closed']:raise ApiError('Choose a valid meal period and status.')
        m.menu=txt(d,'menu',3,600);m.notes=txt(d,'notes',0,500)
        for key in ['expected','prepared','actual_served','occupied','queue']:setattr(m,key,num(d,key,0,10000))
        for key in ['prepared_kg','leftover_kg','plate_waste_kg']:setattr(m,key,num(d,key,0,10000,False))
        if m.actual_served>m.prepared:raise ApiError('Recorded meals served cannot exceed prepared portions.')
        if m.leftover_kg+m.plate_waste_kg>m.prepared_kg:raise ApiError('Total recorded waste cannot exceed prepared food weight.')
        m.updated=now()
    def commit_meal():
        try:g.db.commit()
        except IntegrityError:g.db.rollback();raise ApiError('A plan already exists for this date and meal period.',409)
    @app.post('/api/meals')
    @auth(True)
    def add_meal():m=Meal();fill_meal(m,data());g.db.add(m);commit_meal();return jsonify(meal=meal_dict(m)),201
    @app.patch('/api/meals/<int:mid>')
    @auth(True)
    def edit_meal(mid):
        m=locked_meal(mid)
        fill_meal(m,data());commit_meal();return jsonify(meal=meal_dict(m))
    @app.delete('/api/meals/<int:mid>')
    @auth(True)
    def delete_meal(mid):
        m=locked_meal(mid)
        if m.status!='planned' or g.db.scalar(select(RSVP).where(RSVP.meal_id==mid)):raise ApiError('Only unconfirmed planned meals can be deleted. Close a meal to preserve its records.',409)
        g.db.delete(m);g.db.commit();return jsonify(ok=True)
    @app.post('/api/meals/<int:mid>/attendance')
    @auth()
    def attendance(mid):
        d=data();m=locked_meal(mid)
        if m.status!='planned' or m.day<datetime.now(timezone(timedelta(hours=5,minutes=30))).date():raise ApiError('Attendance is open only for upcoming planned meals.',409)
        if type(d.get('attending')) is not bool:raise ApiError('Choose attending or skipping.')
        if engine.dialect.name=='postgresql':from sqlalchemy.dialects.postgresql import insert
        else:from sqlalchemy.dialects.sqlite import insert
        g.db.execute(insert(RSVP).values(user_id=g.user.id,meal_id=mid,attending=d['attending']).on_conflict_do_update(index_elements=['user_id','meal_id'],set_={'attending':d['attending']}))
        g.db.commit();return jsonify(meal=meal_dict(m))
    @app.get('/api/feedback')
    @auth()
    def feedback():
        q=select(Feedback,User.name).join(User,User.id==Feedback.user_id)
        if g.user.role!='manager':q=q.where(Feedback.user_id==g.user.id)
        return jsonify(feedback=[dict(id=f.id,name=n,category=f.category,message=f.message,resolved=f.resolved,created=f.created.isoformat()+'Z',mine=f.user_id==g.user.id) for f,n in g.db.execute(q.order_by(Feedback.created.desc()).limit(200))])
    @app.post('/api/feedback')
    @auth()
    def add_feedback():
        throttle('feedback',30);d=data();category=txt(d,'category',1,30)
        if category not in ['Queue','Seating','Food quantity','Food quality','Other']:raise ApiError('Choose a feedback category.')
        f=Feedback(user_id=g.user.id,category=category,message=txt(d,'message',5,1000));g.db.add(f);g.db.commit();return jsonify(id=f.id),201
    @app.patch('/api/feedback/<int:fid>')
    @auth(True)
    def resolve_feedback(fid):
        f=g.db.get(Feedback,fid);d=data()
        if not f:raise ApiError('Feedback not found.',404)
        if type(d.get('resolved')) is not bool:raise ApiError('Resolved must be true or false.')
        f.resolved=d['resolved'];g.db.commit();return jsonify(ok=True)
    @app.delete('/api/feedback/<int:fid>')
    @auth()
    def delete_feedback(fid):
        f=g.db.get(Feedback,fid)
        if not f or f.user_id!=g.user.id:raise ApiError('Feedback not found.',404)
        g.db.delete(f);g.db.commit();return jsonify(ok=True)
    @app.get('/')
    def index():return send_from_directory('static','index.html')
    @app.cli.command('init-db')
    def init_db():Base.metadata.create_all(engine);click.echo('FlowTwin database ready.')
    @app.cli.command('create-manager')
    @click.option('--email',prompt=True)
    @click.option('--name',prompt=True)
    @click.option('--password',prompt=True,hide_input=True,confirmation_prompt=True)
    def create_manager(email,name,password):
        if len(password)<10:raise click.ClickException('Use at least 10 characters.')
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):raise click.ClickException('Enter a valid email.')
        Base.metadata.create_all(engine)
        with Session() as db:
            if db.scalar(select(User).where(User.email==email.lower())):raise click.ClickException('Account exists. This command never promotes an existing account.')
            db.add(User(name=name,email=email.lower(),password=generate_password_hash(password),role='manager'));db.commit()
        click.echo('Manager created. Sign in using the email and password you chose.')
    return app

app=create_app()
if __name__=='__main__':app.run(host='127.0.0.1',port=int(os.environ.get('PORT','5055')))
