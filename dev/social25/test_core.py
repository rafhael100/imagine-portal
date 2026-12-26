import json,sqlite3,time,unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from central import store,serve,DBNAME,datetime,ZONE,PROJECTS


class Core(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        self.db=store(self.path/DBNAME);self.addCleanup(self.db.close)
        self.now=int(time.time())
        def must(value):
            if not value:raise PermissionError()
        def social():return sqlite3.connect(self.path/'social.db')
        with closing(social()) as db: db.execute("CREATE TABLE spaces(k,doc)")
        self.env=dict(must48=must,permits48=lambda u,p,a:a in u['acl'].get(p,[]),DB=self.path/'master',
          PROD56=False,ENV56='dev',con74=social,live74=lambda w:w['enabled'],Deny48=PermissionError,
          staff106=lambda *args:dict(rows=[],counts=[0,0,0]))
        self.u=dict(id='titular',acl={p:['consultar','aprovar','editar'] for p in PROJECTS})
        self.args=dict(action='create',kind='review',project='social',provider='LinkedIn',day=datetime.now(ZONE).date().isoformat())
    def call(self,**kw):return serve(self.env,None,self.u,kw)
    def test_roles(self):
        self.u['id']='reader'
        self.assertEqual(list(self.call()['projects']),['whatsapp'])
        with self.assertRaises(PermissionError):self.call(**self.args)
        self.u['acl']['whatsapp']=['consultar']
        with self.assertRaises(PermissionError):self.call()
    def test_summary(self):
        self.call(**self.args)
        self.assertEqual(self.call(action='summary'),dict(pending=1,warning=True))
    def test_dev(self):
        self.env['PROD56']=True
        with self.assertRaises(PermissionError):self.call()
    def test_review(self):
        ref=self.call(**self.args)['saved']
        self.assertEqual(self.call(**self.args)['saved'],ref)
        self.assertEqual(len(self.call()['rows']),1)
        self.call(action='take',ref=ref,rev=1)
        with self.assertRaises(PermissionError):self.call(action='take',ref=ref,rev=1)
        self.call(action='finish',ref=ref,rev=2)
        self.call(action='reopen',ref=ref,rev=3)
        r=self.call()['rows'][0]
        self.assertEqual(len(r['history']),4)
        self.assertEqual(r['status'],'open')
        self.u['acl']['social'].remove('editar')
        with self.assertRaises(PermissionError):self.call(action='take',ref=ref,rev=4)
        self.u['acl']['social']=[]
        self.assertEqual(self.call()['rows'],[])
    def test_whatsapp(self):
        self.env['staff106']=lambda a,b,q:dict(counts=[26,1,1],rows=[dict(company='Loja',ref=str(q['page']),kind='channel',at=9,state='EXPIRED',level='red',history=[],source='local',assigned=False,done=False,helped=False,token='SECRETO')])
        x=self.call()
        self.assertEqual(x['sources'][0]['state'],'partial')
        self.assertNotIn('SECRETO',str(x))
        self.env['staff106']=lambda *a:1/0
        self.assertEqual(self.call()['sources'][0]['state'],'error')
    def test_social(self):
        w=dict(enabled=True,meta=dict(exp=self.now-3,token='SECRETO'),brand=dict(name='Marca'),_valor=dict(channels24=dict(
                google=dict(bound=dict(exp=self.now+3600)),linkedin=dict(request=dict(at=10,stage='requested',note='SECRETO')))))
        with closing(self.env['con74']()) as db,db:
            db.executemany("INSERT INTO spaces VALUES(?,?)",[(key,json.dumps(dict(w,enabled=key!='C'))) for key in 'ABC'])
        x=self.call()
        self.assertNotIn('SECRETO',str(x))
        self.assertEqual({r['kind'] for r in x['rows']},{'expired','soon','requested'})
        self.assertEqual(len({r['ref'] for r in x['rows']}),6)
        self.assertEqual(len(self.call()['rows']),6)
if __name__=='__main__':unittest.main(verbosity=2)
