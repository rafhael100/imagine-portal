"""Verificações somente leitura para uma integração permanente, sem token de DNS."""
import http.client, json, re, time
from datetime import datetime

class Unavailable(Exception):
    pass

def get_cf(path,secret):
    # Suporte a credencial de conta. O chamador usa o cofre no servidor.
    conn=http.client.HTTPSConnection('api.cloudflare.com',timeout=10)
    try:
        conn.request('GET','/client/v4/accounts/'+path,headers={
            'Authorization':'Bearer '+secret,'Accept':'application/json','Cache-Control':'no-store'})
        res=conn.getresponse()
        if res.status in (401,403):raise Unavailable('permissao')
        if res.status==429:raise Unavailable('limite')
        if res.status!=200 or res.getheader('Location'):raise Unavailable('indisponivel')
        body=res.read(65537)
        if len(body)>65536:raise Unavailable('resposta')
        data=json.loads(body)
        if data.get('success') is not True or not isinstance(data.get('result'),dict):
            raise Unavailable('resposta')
        return data['result']
    finally:conn.close()

def instant(value):
    dt=datetime.fromisoformat(value.replace('Z','+00:00'))
    if not dt.tzinfo:raise ValueError()
    return int(dt.timestamp())

def inspect_account(account,worker,host,credential,*,fetch=get_cf,clock=time.time):
    """Recursos fixados pelo administrador. Nunca obtê-los do briefing ou da IA."""
    if not all(type(k) is str and re.fullmatch('[0-9a-f]{32}',k) for k in (account,worker)):
        return {'estado':'identificador'}
    if type(host) is not str or not re.fullmatch(r'imagine-sites-[a-z0-9-]{1,45}\.[a-z0-9-]{1,63}\.workers\.dev',host):
        return {'estado':'endereco'}
    try:
        value=credential()
        if type(value) is not str or not re.fullmatch(r'[A-Za-z0-9_-]{20,512}',value):return {'estado':'credencial'}
        info=fetch(account+'/tokens/verify',value)
        now=clock()
        if info.get('status')!='active':return {'estado':'inativo'}
        if info.get('not_before') and instant(info['not_before'])>now:return {'estado':'aguardando'}
        expiry=instant(info['expires_on']) if info.get('expires_on') else None
        if expiry is not None and expiry<=now:return {'estado':'expirado'}
        item=fetch(account+'/workers/workers/'+worker,value)
        if item.get('id')!=worker or item.get('name')!=host.split('.')[0]:return {'estado':'recurso'}
        route=item.get('subdomain',{})
        if not (route.get('enabled') is True and route.get('url') in ('https://'+host,'https://'+host+'/')):
            return {'estado':'rota'}
        return dict(estado='leitura_confirmada',expira=expiry,renovar=expiry is not None and expiry-now<=7*86400)
    except Unavailable as refusal:
        reason=str(refusal)
        return {'estado':reason if reason in ('permissao','limite','resposta') else 'indisponivel'}
    except Exception:
        # Sem string de erro do provedor, cabeçalhos, identificadores ou material sensível na resposta.
        return {'estado':'indisponivel'}
