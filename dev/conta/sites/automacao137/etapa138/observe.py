"""Confere o corpo e os cabeçalhos da versão efetivamente publicada."""
import re,json,hashlib

def observe138(catalog,fetch):
    results=[]
    if len(catalog)!=3:raise ValueError('Catálogo incompleto')
    for slug,entry in catalog.items():
        if not re.fullmatch('[a-f0-9]{32}',slug) or slug!=entry['slug']:raise ValueError()
        pages=entry['pages']
        expected={'inicio','servicos','contato'} if entry['kind']=='site' else {'inicio'}
        if set(pages)!=expected:raise ValueError()
        for page,expected_html in pages.items():
            status,headers,received=fetch('?mostra138='+slug+'&pagina='+page)
            if status!=200:raise ValueError('Status '+str(status))
            if not all(t in headers.get(k,'').lower() for k,t in [('content-type','text/html'),('x-robots-tag','noindex'),('cache-control','no-store'),('referrer-policy','no-referrer')]):raise ValueError('Cabeçalhos')
            matches=re.findall('<style nonce="([a-zA-Z0-9_-]+)">',received)
            if len(matches)!=1 or ('nonce-'+matches[0]) not in headers.get('content-security-policy',''):raise ValueError('Política de conteúdo')
            if 'set-cookie' in headers:raise ValueError('Sessão inesperada')
            normalized=received.replace('<style nonce="'+matches[0]+'">','<style>',1)
            if normalized!=expected_html:raise ValueError('Corpo divergente')
            results.append(dict(formato=entry['kind'],pagina=page,sha=hashlib.sha256(normalized.encode()).hexdigest()))
    if len(results)!=5 or fetch('?mostra138='+'0'*32+'&pagina=inicio')[0]!=404:raise ValueError('Isolamento da publicação')
    return results
