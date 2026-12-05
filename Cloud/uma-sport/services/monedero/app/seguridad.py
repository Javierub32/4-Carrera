from dataclasses import dataclass

from fastapi import Header, HTTPException, status


@dataclass(frozen=True)
class Usuario:
    id: str
    email: str
    roles: frozenset[str]

    def tiene_rol(self, rol: str) -> bool:
        return rol in self.roles


def usuario_actual(
    x_usuario_id: str | None = Header(default=None),
    x_usuario_rol: str = Header(default="usuario"),
) -> Usuario:
    """Modo de desarrollo: el usuario llega en cabeceras, sin autenticar.
    ADR-003 decide sustituirlo por la validación del token de acceso en cada servicio."""
    if not x_usuario_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Falta la cabecera X-Usuario-Id")
    return Usuario(id=x_usuario_id, email=f"{x_usuario_id}@uma.es", roles=frozenset({x_usuario_rol}))
