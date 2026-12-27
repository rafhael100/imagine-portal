"""Teste offline no Chromium. Uso: python3 navegador.py caminho/adminFixture.json"""
import json,os,sys,runpy,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
ajustar=runpy.run_path(str(Path(__file__).with_name('reparo.py')))['ajustar111']
def trecho(s,name):
    i=s.index('async function '+name+'(')
    return s[i:s.index('\n}',i)+2]
def roteiro(h):
    # Usa os manipuladores do painel. Registra os pedidos sem enviá-los.
    scaffold="""
    const calls=[],work={tasks:[{id:'registro',rev:2}]},team={people:[]},data={projects:{}},
          desk49={},current49=null,view49=null,client49=false,review50=false,tab49='Contratos';
    const api=async(op,v)=>{calls.push([op,v]);return {}},c49=async(op,v)=>{
      if(op!=='contracts82')return api(op,v);
      let rows=['legacy','accepted'].map((state,i)=>({state,num:'QA'+i,service:'Ativo',title:'Plano',org:'Lab',
        life:{state:'normal'},issued:'2026-12-27',ref:'PED',docs:[{state,num:'QA'+i}]}));
      return {rows:rows.filter(x=>x.num.includes(v.search)),week:'2026-12-29'};
    };
    const hide=()=>{},refresh=()=>{},people=()=>{},action49=()=>{},reload49=()=>{},run=fn=>fn();
    const E=s=>String(s),drawDesk79=s=>document.querySelector('main').innerHTML=s;
    const stages82={legacy:'Sem aceite eletrônico registrado',accepted:'Aceito'};
    """
    return scaffold+'\n'+'\n'.join(trecho(h,n) for n in ('submit','submit49','forms53'))+'\n'+h[h.index('let registry82,openDoc82;'):h.index('\n',h.index("if(ev.target.id==='query82'"))]+"""
    async function tryForm(name,id){
      const form=document.createElement('form');form.id=name;
      form.innerHTML='<input type=hidden name=id><input name=title value=QA>';
      form.elements.namedItem('id').value=id;document.body.append(form);
      calls.length=0;
      try{await submit(form);return calls.slice()}catch(e){return e.message}finally{form.remove()}
    }
    """
def main(raw):
    if 'data-admin-origin=' not in raw:raw=raw.replace('<html ','<html data-admin-origin="110" ',1)
    new=ajustar(raw)
    try:ajustar(new)
    except ValueError:pass
    else:raise AssertionError('Aplicação duplicada')
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        for width in (1366,390):
            for html,before in ((raw,True),(new,False)):
                p=b.new_page(viewport={'width':width,'height':845})
                p.route('**/*',lambda r:r.abort())
                p.set_default_timeout(2300)
                p.set_content('<main></main>')
                p.add_script_tag(content=roteiro(html))
                for form,op,i in [('task','criar',''),('task','editar','registro'),('member','invite',''),
                                ('sale49','sale','registro'),('course49','course',''),('project49','edit','registro')]:
                    result=p.evaluate('([a,b])=>tryForm(a,b)',[form,i])
                    if before:assert isinstance(result,str) and 'endsWith' in result,result
                    else:assert len(result)==1 and result[0][0]==op and result[0][1]['id']==i,result
                p.evaluate('adminPanel82()')
                f=p.locator('#filter82')
                def visible():return p.locator('[data-row82]:visible').count()
                assert visible()==2
                f.select_option(label='Sem aceite eletrônico registrado')
                assert visible()==1
                p.get_by_text('Pesquisar',exact=True).click()
                assert visible()==(2 if before else 1)
                if not before:
                    q=p.locator('#query82')
                    q.fill('QA1');q.press('Enter')
                    assert visible()==0 and p.locator('#empty82').is_visible()
                    q.fill('QA0');q.press('Enter')
                    assert visible()==1 and f.input_value()=='Sem aceite eletrônico registrado'
                    p.get_by_text('Limpar',exact=True).click()
                    assert visible()==2 and f.input_value()=='' and q.input_value()==''
                print('QA111',width,'px', 'falhas reproduzidas' if before else '6 envios, ID, pesquisa, Enter e limpeza OK')
                p.close()
        b.close()
if __name__=='__main__':main(json.loads(Path(sys.argv[1]).read_text())['h'])
