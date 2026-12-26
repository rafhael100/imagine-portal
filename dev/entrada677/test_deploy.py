from install import transition
for fail in (True,False):
    code=['old']
    def verify(new):
        if new and fail:raise RuntimeError('synthetic')
    try:transition('old','new',True,lambda:code[0],lambda n:code.__setitem__(0,n),lambda:None,lambda:None,verify)
    except RuntimeError:assert fail
    assert code[0]==('old' if fail else 'new')
print('OK apply e reversão')
