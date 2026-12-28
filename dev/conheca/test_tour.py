"""Ensaios autocontidos em memória, sem servidor, conta externa ou serviço pago."""
import hashlib,json,re,sqlite3,unittest
from contextlib import contextmanager,closing
from pathlib import Path
from types import SimpleNamespace
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import integrar

def require(ok,*args):
    if not ok:raise PermissionError

class TestTour(unittest.TestCase):
    def setUp(self):
        self.ts=1800000000
        self.key='file:tour-test-'+str(id(self))+'?mode=memory&cache=shared'
        self.db=self.con()
        self.db.executescript("""
        create table work83(k,oid,offer,number);
        create table sales80(k,id,state,created,nonce,data);
        create table life82(num,state);
        insert into work83 values('A','o','whatsapp','w');
        insert into sales80 values('A','o','paid',1700000000,'','{}');""")
        self.parts=integrar.files()
        guides=json.loads(self.parts['roteiros.json'])
        self.g=dict(ENV56='dev',PROD56=False,need80=require,owner74=lambda:'admin',
            catalog80=lambda:{k:1 for k in guides if k not in ('growth','universidade')},
            code89=lambda *v:hashlib.sha256(json.dumps(v).encode()).hexdigest()[:24],
            now80=lambda:self.ts,transaction80=self.tx,con74=self.con,closing=closing,principal82=lambda d,a:require(a['k'] in ('A','B')),
            json=json,re=re,must48=require,permits48=lambda u,p,v:v in u,
            TOURS_FC={k:(v[0],[s[0] for s in v[2]]) for k,v in guides.items()})
        exec(self.parts['eventos.py'],self.g)
        self.a=dict(k='A',csrf='ok',demo=True)
        self.msg=dict(op='tourFaisca',csrf='ok',product='crm',event='open',step=-1,visit='a'*32)
    def tearDown(self):self.db.close()
    def con(self):return sqlite3.connect(self.key,uri=True)
    @contextmanager
    def tx(self):
        with closing(self.con()) as d,d:yield d
    def add(self,**kw):return self.g['evento_faisca'](self.a,{**self.msg,**kw})
    def stats(self,app='portal',rights=('consultar','aprovar')):
        return self.g['relatorio_faisca'](SimpleNamespace(app=app),rights)['rows']
    def test_fields(self):
        for x in [dict(csrf='other'),dict(k='B'),dict(visit='?'),dict(event='payment'),dict(step=True),
            dict(event='step',step=6),dict(event='interact',step=-1),dict(product='xyz'),dict(product=[]),
            dict(event='cart',product='growth',orderRef='1'*32),dict(event='cart',orderRef='no'),
            dict(company='Nome'),dict(extra='Email')]:
            with self.subTest(list(x)):self.assertRaises(PermissionError,self.add,**x)
        self.assertEqual(self.stats()[0]['clients'],0)
    def test_isolation(self):
        self.add();self.add()
        self.assertEqual(self.stats()[0]['open'],1)
        self.a['k']='B';self.add()
        self.assertEqual(self.stats()[0]['clients'],2)
        self.assertNotIn('visit',self.stats()[0])
        self.assertNotIn('company',self.stats()[0])
        self.a['k']='C';self.assertRaises(PermissionError,self.add)
        self.a['demo']=False;self.assertRaises(PermissionError,self.add)
    def test_permissions(self):
        self.assertRaises(PermissionError,self.stats,'crm')
        self.assertRaises(PermissionError,self.stats,'portal',['consultar'])
        self.assertRaises(PermissionError,self.stats,'portal',['aprovar'])
        self.g['PROD56']=True
        self.assertRaises(PermissionError,self.add);self.assertRaises(PermissionError,self.stats)
        self.g.update(PROD56=False,ENV56='stage')
        self.assertRaises(PermissionError,self.add);self.assertRaises(PermissionError,self.stats)
    def test_actions(self):
        self.add();self.add(event='start')
        self.assertRaises(PermissionError,self.add,event='complete')
        for n in range(6):self.add(event='step',step=n)
        self.add(event='interact',step=1)
        self.add(event='complete');self.add(event='plans')
        z=self.stats()[0]
        self.assertEqual((z['complete'],z['interest'],z['complementary'],z['paid']),(1,'Próximo contato',1,0))
        self.ts+=31*86400
        self.assertEqual(self.stats()[0]['open'],0)
        self.add()
        self.assertEqual(self.db.execute('select count(*) from fc_tours').fetchone()[0],1)
    def test_order(self):
        self.add();self.add(event='plans');self.add(event='cart',orderRef='f'*32)
        self.assertEqual(self.stats()[0]['abandoned'],0)
        self.ts+=86401
        for k,product,nonce,state in [('B','crm','f','paid'),('A','seo','f','paid'),('A','crm','1','paid'),('A','crm','f','pending')]:
            with self.db:self.db.execute('insert into sales80 values(?,?,?,?,?,?)',(k,product,state,self.ts,nonce*32,json.dumps({'q':{'items':[dict(offer=product)]}})))
        z=self.stats()[0]
        self.assertEqual((z['paid'],z['abandoned']),(0,1))
        with self.db:self.db.execute("update sales80 set state='paid' where state='pending'")
        z=self.stats()[0]
        self.assertEqual((z['paid'],z['abandoned']),(1,0))
    def test_limit(self):
        for i in range(160):self.add(visit='%032x'%i)
        self.assertRaises(PermissionError,self.add,visit='b'*32)
        self.ts+=61;self.add(visit='b'*32)
    def test_pack(self):
        self.assertEqual(len(self.stats()),11)
        self.assertEqual(sum(len(s) for n,s in self.g['TOURS_FC'].values()),42)
        js=integrar.scripts(self.parts)
        self.assertNotRegex(js,r'fetch\(|XMLHttpRequest|localStorage|sessionStorage|https?://|innerHTML\s*=\s*data\.')
        self.assertIn('v.localService',js)
        self.assertRaises(ValueError,integrar.integrate,b'class Endpoint(BaseHTTPRequestHandler):pass',self.parts)
        self.assertRaises(ValueError,integrar.page_fc,'</style>','',js+'</script>')
    def test_pending(self):
        sample=dict(delegated=False,offer='site',state='accepted',payment='paid')
        rows=[sample,dict(sample,offer='seo',payment='pending'),dict(sample,offer='crm',state='pending',delegated=True)]
        self.assertEqual(self.g['pendencias_faisca'](rows),[dict(offer='seo',review=False)])

if __name__=='__main__':unittest.main()

