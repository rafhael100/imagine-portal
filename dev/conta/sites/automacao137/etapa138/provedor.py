def completion138(role,q):
    from jobs import request
    key=getkey()
    if not key:raise RuntimeError('Projeto indisponível')
    data=dict(model='gpt-5.4-mini',service_tier='default',input=q,instructions=role,store=False,max_output_tokens=512)
    r=request('api.openai.com','/v1/responses',key,data)
    if r['status']!='completed' or r.get('service_tier','default')!='default':raise ValueError()
    answer=''.join(p['text'] for m in r['output'] if m['type']=='message' for p in m['content'] if p['type']=='output_text')
    u=r['usage']
    ni,no=u['input_tokens'],u['output_tokens']
    if ni+no!=u['total_tokens']:raise ValueError()
    return answer,ni,u['input_tokens_details']['cached_tokens'],no
