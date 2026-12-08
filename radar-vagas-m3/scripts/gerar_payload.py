import json
from pathlib import Path
p=Path('exemplos/f01')
d={'curriculo':json.loads((p/'curriculo.json').read_text(encoding='utf-8')),
   'conjunto_vagas':json.loads(Path('insumos/m3_radar_vagas/conjunto_vagas.json').read_text(encoding='utf-8'))}
Path('payload.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print('payload.json criado com dados fictícios do kit.')
