import json
import textwrap
import unittest
from pathlib import Path
from bridge import server


class Pages(unittest.TestCase):
    def test_clients(self):
        for folder in ('submod','android'):
            path = Path(__file__).resolve().parents[1] / folder / 'ConversaLivre'
            source = (path / 'conversa_livre.rpy').read_text('utf8')
            fn = source[source.index('    def pages('):source.index('    def send(')]
            env = dict(CODES=server.EXPRESSIONS, safe=str, fill_name=str)
            exec(textwrap.dedent(fn), env)
            for code in server.EXPRESSIONS:
                raw = json.dumps(dict(falas=[dict(texto='Texto ' * 18, expressao=code)] * 14))
                data = server.decode({'choices':[{'message':{'content':raw}}]},'grok')
                boxes = env['pages'](data['texto'], data['expressoes'], code)
                self.assertEqual(len(boxes),14)
                for left, right in zip(boxes,boxes[1:]):
                    self.assertNotEqual(left[1],right[1])
                    self.assertIn(right[1],server.EXPRESSIONS)
            self.assertGreater(len(env['pages']('abc ' * 400, None, '1hua')),5)
            self.assertEqual(env['pages']('ok', None, 'bad'), [('ok','1eua')])
