"""Exporta el contrato OpenAPI de un servicio a YAML sin arrancarlo.

Se ejecuta desde la carpeta del servicio (lo hace «make openapi»):

    uv run --with pyyaml python ../../scripts/exportar_openapi.py ../../docs/api/pistas.yaml
"""

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path.cwd()))

from app.main import app  # noqa: E402

destino = Path(sys.argv[1])
destino.parent.mkdir(parents=True, exist_ok=True)
esquema = app.openapi()
esquema["servers"] = [{"url": "http://localhost/api", "description": "API Gateway local"}]
texto = yaml.safe_dump(esquema, sort_keys=False, allow_unicode=True, width=100)
destino.write_text("# Generado con «make openapi» a partir del código: no editar a mano\n" + texto)
print(f"{destino}: {len(esquema.get('paths', {}))} rutas")
