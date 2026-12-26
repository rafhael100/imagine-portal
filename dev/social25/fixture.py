import json,sys
from pathlib import Path

def build(folder):
    src=Path(folder).resolve()
    sys.path[:0]=[str(src/'r105'),str(src/'r106')]
    from qa105 import g
    from qa102 import parts100,parts101
    from build101 import settings101
    from build100 import adminpage100
    from build83 import desk83
    from pack83 import parts83
    from build89 import adminpage89
    from pack89 import parts89
    from build102 import admin102
    from pack102 import parts102
    from build106 import render106
    from pack106 import parts106
    fixture=json.loads((src/'r83/adminFixture.json').read_text())
    h=adminpage89(desk83(fixture['h'],parts83),parts89)
    h=admin102(settings101(adminpage100(h,parts100)),parts102)
    h=h.replace('main.prepend(box);','main.prepend(box);'+(src/'r104/admin.js').read_text(),1)
    h=g['page105'](h,'admin')
    return render106(h,'admin',parts106()['ui'].replace('@@SPARK@@',g['face105'])),fixture
if __name__=='__main__':
    print(len(build(sys.argv[1])[0]))
