import os
from flask import Flask, render_template, session, redirect, url_for
from flask_bootstrap import Bootstrap
from flask_moment import Moment
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import DataRequired
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hard to guess string'
app.config['SQLALCHEMY_DATABASE_URI'] =\
    'sqlite:///' + os.path.join(basedir, 'data.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

bootstrap = Bootstrap(app)
moment = Moment(app)
db = SQLAlchemy(app)
migrate = Migrate(app, db)


class Disc(db.Model):
    __tablename__ = 'disc'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    alunos = db.relationship('Aluno', backref='role', lazy='dynamic')

    def __repr__(self):
        return '<Disciplina %r>' % self.name


class Aluno(db.Model):
    __tablename__ = 'aluno'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(64), unique=True, index=True)
    disc_name = db.Column(db.String(64), db.ForeignKey('disc.name'))

    def __repr__(self):
        return '<Aluno %r>' % self.nome


class NameForm(FlaskForm):
    name = StringField('Cadastre o novo aluno:', validators=[DataRequired()])
    disc = SelectField(u'Disciplina associada', choices=[('DSWA5'), ('GPSA5'), ('IHCA5'), ('SODA5'), ('PJIA5'), ('TCOA5')])
    submit = SubmitField('Cadastrar')


@app.shell_context_processor
def make_shell_context():
    return dict(db=db, Aluno=Aluno, Disc=Disc)


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html', current_time=datetime.utcnow()), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

@app.route('/')
def home():
    return render_template('user.html', current_time=datetime.utcnow())


@app.route('/alunos', methods=['GET', 'POST'])
def index():
    form = NameForm()
    alunos_all = Aluno.query.order_by(Aluno.nome).all();
    print(alunos_all);
    if form.validate_on_submit():
        aluno = Aluno.query.filter_by(nome=form.name.data).first()
        if aluno is None:
            aluno_disc = Disc.query.filter_by(name=form.disc.data).first();
            aluno = Aluno(nome=form.name.data, disc_name=aluno_disc);
            db.session.add(aluno)
            db.session.commit()
            session['known'] = False
        else:
            session['known'] = True
        session['name'] = form.name.data
        return redirect(url_for('index'))
    return render_template('index.html', form=form,
                           alunos_all=alunos_all);