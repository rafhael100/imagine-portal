import unittest
from pathlib import Path
from unittest.mock import patch
import instalar as release
import preparar


class Operation(unittest.TestCase):
    def test_require_dev(self):
        for value in ('','prod','staging'):
            with patch.object(release,'safe') as safe:
                safe.return_value.read_text.return_value=value
                with self.assertRaises(RuntimeError):release.dev()

    def test_checksums(self):
        folder=Path(__file__).resolve().parent
        self.assertEqual(len(release.FILES),7)
        self.assertEqual(len(preparar.FILES),9)
        for files in [release.FILES,preparar.FILES]:
            for name,h in files.items():
                self.assertEqual(release.digest((folder/name).read_bytes()),h)

    def test_swap(self):
        old=('api','adaptador')
        new=('nova','privado')
        for problem in ('partial','health','none'):
            state=list(old)
            restarts=[]
            def write(i,raw):
                if problem=='partial' and raw==new[0]:raise RuntimeError()
                state[i]=raw
            def health(installed):
                if installed and problem=='health':raise RuntimeError()
            def change():
                release.transition(old,new,lambda:tuple(state),write,lambda:restarts.append(tuple(state)),health,True)
            if problem=='none':
                change()
                self.assertEqual(restarts,[new])
            else:
                with self.assertRaises(RuntimeError):change()
                self.assertEqual(restarts[-1],old)
                self.assertEqual(tuple(state),old)

    def test_interrupted(self):
        with self.assertRaisesRegex(RuntimeError,'Mudança'):
            release.transition(('a','b'),('A','B'),lambda:('a','z'),None,None,None,True)
