from pathlib import Path
HERE=Path(__file__).resolve().parent
def parts():
    def text(n):return (HERE/n).read_text()
    return dict(helpers=text('patch.py').split('def assemble2(')[0],
        js=text('panel.js')+'\n'+text('dashboard.js')+'\n'+text('sharing.js'),css=text('panel.css')+'\n'+text('dashboard.css'),
        flow=text('flow.py')+'\n'+text('review.py')+'\n'+text('evidence.py'),data=text('data.php')+'\n'+text('replies.php').removeprefix('<?php'),
        bridge=text('bridge.php'))
