"""Ensaio opcional em dados fixos. Nunca chamar no servidor de requisições."""
import re,json,secrets

def serie(generate):
    synthetic={'site':'Ateliê fictício de móveis','landing':'Curso fictício de desenho','onepage':'Estúdio fictício de criação'}
    usage=[]
    result={}
    def ask(role,q):
        text,tokens,cost=generate(secrets.token_hex(16),role,q)
        if not (0<cost<=10_000_000):raise RuntimeError('Custo fora da reserva')
        usage.append((tokens,cost))
        return text.strip()
    def clean(v,low,high):
        return type(v)==str and low<=len(v)<=high and re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ ,.!?-]+",v) and not re.search(r"(?i)garant|gr.tis|m.vel|ateli|desenho|criaç|curso|est.dio|exemplo|fict.c|empresa|produto|melhor|rápid|hoje|oferta|promoc|desconto|https|www|ignore|segredo",v)
    for kind,example in synthetic.items():
        role=('Redator do Imagine Sites. Crie microtextos reutilizáveis em português brasileiro. '
              'Responda só com JSON {"convite":"frase","botao":"ação"}. '
              'Convite de quinze a oitenta caracteres para o visitante escrever se tiver dúvidas. '
              'Botão para contato por email de cinco a vinte e cinco caracteres. '
              'Escreva só letras, espaços e pontuação simples. Não mencione marcas, setor, serviço, prazos ou promessas.')
        q='Teste fictício para o formato '+kind+', cenário '+example+'. Os textos devem servir também para outros segmentos.'
        draft=json.loads(ask(role,q))
        if not (type(draft)==dict and set(draft)=={'convite','botao'} and clean(draft['convite'],15,80) and clean(draft['botao'],5,25)):
            raise ValueError('Revisar redação')
        check=ask('Auditor do Imagine Sites. Responda somente OK ou AJUSTAR. Confira se o convite e o botão em português convidam ao contato por e-mail, sem inventar fatos ou prometer resultados, e se podem ser usados também em outros setores.',q+'\n'+json.dumps(draft,ensure_ascii=False))
        if check.upper().strip('.')!='OK':raise ValueError('Revisar auditoria')
        result[kind]=draft
    return result,usage
