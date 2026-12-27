"""Testes sem dados reais. Rodar python3 -IB test_atalhos.py."""
from pathlib import Path
import runpy
import unittest

m=runpy.run_path(str(Path(__file__).with_name('atalhos.py')))
URL='https://portal-dev.imaginecomunica.com.br'
MENU='<a href="${esc(BOOT.portal)}">Meus aplicativos ${icon("arrowup")}</a>'
BILLING='<a href="${esc(BOOT.portal)}">Faturas no Portal</a>'
FIN="""<a href="${start}">${icon('grid')}${staff?'Trocar projeto':native?'Voltar ao produto':'Meus aplicativos'}</a>"""
SRC="def box24():\n    return f'''"+m['BEFORE']+"'''\nclass Endpoint(BaseHTTPRequestHandler):pass\n"


class Links(unittest.TestCase):
    def build(self,dev=True,fin=FIN):
        ctx=dict(PORT=URL+'/via-conta/',ORIGIN={'portal':URL},ENV56='dev' if dev else 'prod',
                 PROD56=not dev,BaseHTTPRequestHandler=object,TEMPLATE25=MENU+BILLING,agentView2612=MENU+BILLING,
                 PAGE75=fin)
        exec(m['integrate'](SRC.encode()),ctx)
        return ctx

    def test_shared(self):
        self.assertEqual(self.build()['box24'](),'<a href="'+URL+'/contratar/#aplicativos">Meus aplicativos</a>')

    def test_agents(self):
        for name in ('agentView2612','TEMPLATE25'):
            self.assertEqual(self.build()[name],MENU.replace('${esc(BOOT.portal)}',URL+'/contratar/#aplicativos')+BILLING)

    def test_finance(self):
        for prev in ('start',"!staff&&!native&&['main','shop'].includes(D.mode)?'/contratar/#inicio':start",
                     "!staff&&!native&&D.mode==='shop'?'/contratar/#aplicativos':start"):
            self.assertEqual(self.build(fin=FIN.replace('start',prev))['PAGE75'],
                             FIN.replace('start',"staff||native?start:'/contratar/#aplicativos'"))

    def test_prod(self):
        g=self.build(False)
        self.assertEqual(g['PAGE75'],FIN)
        self.assertEqual(g['TEMPLATE25'],MENU+BILLING)
        self.assertIn('/via-conta/painel',g['box24']())

    def test_fail_closed(self):
        for source in ('',SRC+SRC,SRC.replace('Meus aplicativos','Portal')):
            with self.assertRaises(RuntimeError):m['integrate'](source.encode())
        with self.assertRaises(ValueError):self.build(fin=FIN.replace('start','unknown'))

    def test_reversal(self):
        writes=['old']
        def check():
            if writes[-1]=='new':raise ValueError
        with self.assertRaises(ValueError):
            m['exchange']('old','new',lambda:writes[-1],writes.append,lambda:None,check)
        self.assertEqual(writes,['old','new','old'])

    def test_concurrent(self):
        with self.assertRaises(RuntimeError):
            m['exchange']('old','new',lambda:'other',self.fail,self.fail,self.fail)


if __name__=='__main__':unittest.main()
