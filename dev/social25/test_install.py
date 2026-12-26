"""Dry run of plan, apply, verify, recovery and concurrent revision refusal."""
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock
from pathlib import Path
import release as r

parts=r.module(r.PREV/'build21.py')['parts']()
assembly=r.module(r.PREV/'patch.py')['assemble2']
stub=b"""def logout104(): pass
def api74(): pass
def manage49(ctx,u,b):
    if b.get('op')=='notices106':return staff106(ctx,u,b)
class Endpoint(BaseHTTPRequestHandler): pass
if False:
    if not PROD56:
        init74();init75()
"""
old=assembly(stub,b"<?php if($op==='admin48.notices106'){exit;}",parts,True)[0]
base=r.module(r.PREVIOUS/'patch.py')['assemble22'](old)
prior=base
base=r.module(r.LAST/'patch.py')['assemble23'](prior)
previous=base
base=r.module(r.PRIOR/'patch.py')['assemble24'](base)
target=r.module(r.HERE/'patch_admin.py')['patch'](r.module(r.HERE/'patch.py')['assemble25'](base))
assert b'function imagineInbox(' in target and b'function chat25()' in target

assert b'function manage24' in target
assert b'function brand()' in target and b'function save23(' in target
assert b'function calendarGrid22' in target and b'def slots22' in target
with TemporaryDirectory() as temp:
    path=Path(temp)/'local.py'
    path.write_bytes(base)
    r.BASE22=Path(temp)/'v22'
    r.BASE22.write_bytes(old)
    r.BASE23=Path(temp)/'v23'
    r.BASE23.write_bytes(prior)
    r.BASE24=Path(temp)/'v24'
    r.BASE24.write_bytes(previous)
    r.BACKUP=Path(temp)/'qa/api.before'
    r.checked=lambda p:p
    r.time=SimpleNamespace(sleep=lambda t:None)
    r.http25check=Mock()
    restart=Mock()
    x=SimpleNamespace(code=path,verify=Mock(),ns=dict(restart=restart,health=Mock()))
    ns=dict(x=x,g=dict(new106=lambda p,b:p.write_bytes(b)),v1=dict(gateV=Mock()),test2=Mock(),http2=Mock())
    r.install('plan',ns)
    assert path.read_bytes()==base and not r.BACKUP.exists() and not restart.called
    r.http25check.side_effect=RuntimeError('test')
    try:r.install('apply',ns)
    except RuntimeError:pass
    else:raise AssertionError('missing rollback')
    assert path.read_bytes()==r.BACKUP.read_bytes()==base and restart.call_count==2
    r.http25check.side_effect=None
    for mode in ('apply','verify','apply'):r.install(mode,ns)
    assert path.read_bytes()==target and restart.call_count==3
    path.write_bytes(target+b'\n')
    try:r.install('back',ns)
    except AssertionError:pass
    else:raise AssertionError('concurrent revision overwritten')
    assert path.read_bytes()!=base and restart.call_count==3
print('OK - Dev installer simulation')
