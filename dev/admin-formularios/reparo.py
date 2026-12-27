"""Imagine Admin R111. Transformação local da interface de homologação."""
def ajustar111(h):
    import re
    if 'data-admin-origin="110"' not in h or 'data-forms="111"' in h:
        raise ValueError('Conferir origem e versão do painel')
    def change(a,b):
        nonlocal h
        if h.count(a)!=1:raise ValueError('Conferir ponto de integração '+a[:38])
        h=h.replace(a,b,1)
    change('data-admin-origin="110"','data-admin-origin="110" data-forms="111"')
    # Um controle name=id assume a propriedade form.id. Ler o atributo do formulário.
    for fn in ['submit(f)','submit49(f,b)','forms53(f,b)']:
        start='async function '+fn+'{'
        if h.count(start)!=1:raise ValueError('Conferir '+fn)
        i=h.index(start)
        j=h.index('\n}',i)
        x=h[i:j]
        y,n=re.subn(r'\bf\.id\b', 'formKey111',x)
        if not n:raise ValueError('Identificador ausente em '+fn)
        change(x,y.replace(start,start+"\n const formKey111=Element.prototype.getAttribute.call(f,'id')||'';"))
    change("adminPanel82(tab='list',search='')","adminPanel82(tab='list',search='',state111='')")
    key="document.getElementById('empty82').hidden=!!n}"
    change(key,key+"""
 if(filter&&state111){
  if(!Array.from(filter.options).some(o=>o.value===state111))filter.add(new Option(state111,state111));
  filter.value=state111;filter.onchange()
 }""")
    change("adminPanel82('list',el('query82').value)","adminPanel82('list',el('query82').value,el('filter82').value)")
    change("adminPanel82('list',ev.target.value)","adminPanel82('list',ev.target.value,document.getElementById('filter82').value)")
    return h
