"""AI-assisted bilingual problem bank. Local prototype, not an authenticated service."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

SCHEMA = Path(__file__).with_name('schema.sql').read_text()

class Problem(BaseModel):
    topic: str = Field(min_length=1, max_length=80)
    difficulty: int = Field(ge=1, le=5)
    source: str = Field(min_length=1, max_length=200)
    year: int | None = Field(default=None, ge=1800, le=2100)
    english: str = Field(min_length=1, max_length=10000)
    bengali: str = Field(min_length=1, max_length=10000)

class Student(BaseModel):
    alias: str = Field(min_length=1, max_length=80)

class Attempt(BaseModel):
    problem_id: int = Field(gt=0)
    solved: bool

def create_app(db_path=None):
    path = db_path or os.getenv('PROBLEM_BANK_DB', 'problems.db')
    @contextmanager
    def db():
        con = sqlite3.connect(path)
        con.row_factory = sqlite3.Row
        con.execute('PRAGMA foreign_keys=ON')
        try:
            with con:
                yield con
        finally:
            con.close()
    with db() as con:
        con.executescript(SCHEMA)
    api = FastAPI(title='Olympiad Problem Bank', version='0.1.0')
    select = 'SELECT p.*, t.name AS topic FROM problems p JOIN topics t ON t.id=p.topic_id'
    def require(con, table, ident):
        if not con.execute(f'SELECT 1 FROM {table} WHERE id=?', (ident,)).fetchone():
            raise HTTPException(404, f'{table} record not found')
    @api.get('/health')
    def health():
        return {'status':'ok'}
    @api.post('/problems', status_code=201)
    def add_problem(p: Problem):
        with db() as con:
            con.execute('INSERT OR IGNORE INTO topics(name) VALUES (?)', (p.topic.strip().lower(),))
            tid = con.execute('SELECT id FROM topics WHERE name=?', (p.topic.strip().lower(),)).fetchone()[0]
            pid = con.execute('INSERT INTO problems(topic_id,difficulty,source,year,english,bengali) VALUES (?,?,?,?,?,?)', (tid,p.difficulty,p.source,p.year,p.english,p.bengali)).lastrowid
            return dict(con.execute(select+' WHERE p.id=?',(pid,)).fetchone())
    def filters(topic, difficulty, q):
        clauses, args = [], []
        if topic is not None:
            clauses.append('t.name=?'); args.append(topic.strip().lower())
        if difficulty is not None:
            clauses.append('p.difficulty=?'); args.append(difficulty)
        if q is not None:
            clauses.append('(instr(lower(p.english),lower(?))>0 OR instr(p.bengali,?)>0)'); args.extend([q,q])
        return (' WHERE '+' AND '.join(clauses) if clauses else ''), args
    @api.get('/problems')
    def list_problems(topic: str | None=None, difficulty: int | None=Query(None,ge=1,le=5), q: str | None=Query(None,max_length=200), limit: int=Query(50,ge=1,le=100), offset: int=Query(0,ge=0)):
        where,args=filters(topic,difficulty,q)
        with db() as con:
            return [dict(r) for r in con.execute(select+where+' ORDER BY p.id LIMIT ? OFFSET ?',(*args,limit,offset))]
    @api.get('/problems/random')
    def random_problem(topic: str | None=None, difficulty: int | None=Query(None,ge=1,le=5)):
        where,args=filters(topic,difficulty,None)
        with db() as con:
            r=con.execute(select+where+' ORDER BY RANDOM() LIMIT 1',args).fetchone()
            if not r: raise HTTPException(404,'No matching problems')
            return dict(r)
    @api.get('/problems/{problem_id}')
    def get_problem(problem_id: int):
        with db() as con:
            require(con,'problems',problem_id)
            return dict(con.execute(select+' WHERE p.id=?',(problem_id,)).fetchone())
    @api.post('/students', status_code=201)
    def add_student(s: Student):
        with db() as con:
            ident=con.execute('INSERT INTO users(alias) VALUES (?)',(s.alias,)).lastrowid
            return {'id':ident,'alias':s.alias}
    @api.post('/students/{student_id}/attempts',status_code=201)
    def add_attempt(student_id:int,a:Attempt):
        with db() as con:
            require(con,'users',student_id); require(con,'problems',a.problem_id)
            ident=con.execute('INSERT INTO attempts(user_id,problem_id,solved) VALUES (?,?,?)',(student_id,a.problem_id,int(a.solved))).lastrowid
            return {'id':ident,**a.model_dump()}
    @api.get('/students/{student_id}/progress')
    def progress(student_id:int):
        with db() as con:
            require(con,'users',student_id)
            r=con.execute('SELECT COUNT(*) AS attempts, COUNT(DISTINCT CASE WHEN solved=1 THEN problem_id END) AS solved FROM attempts WHERE user_id=?',(student_id,)).fetchone()
            return dict(r)
    @api.get('/students/{student_id}/next')
    def recommend(student_id:int,topic:str|None=None):
        with db() as con:
            require(con,'users',student_id)
            last=con.execute('SELECT p.difficulty,a.solved FROM attempts a JOIN problems p ON p.id=a.problem_id JOIN topics t ON t.id=p.topic_id WHERE a.user_id=? AND (? IS NULL OR t.name=?) ORDER BY a.id DESC LIMIT 1',(student_id,topic,topic)).fetchone()
            target=1 if last is None else min(5,max(1,last['difficulty']+(1 if last['solved'] else -1)))
            row=con.execute(select+' WHERE (? IS NULL OR t.name=?) AND NOT EXISTS (SELECT 1 FROM attempts a WHERE a.user_id=? AND a.problem_id=p.id AND a.solved=1) ORDER BY abs(p.difficulty-?), p.id LIMIT 1',(topic,topic,student_id,target)).fetchone()
            if not row: raise HTTPException(404,'No unsolved matching problems')
            return {'target_difficulty':target,'problem':dict(row)}
    return api
