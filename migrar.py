import logging
from pathlib import Path

import psycopg

from asistente_ventas.config import settings


logger = logging.getLogger(__name__)
MIGRACION = Path(__file__).parent / "migraciones" / "001_catalogo_y_pedidos.sql"


def main() -> None:
    sql = MIGRACION.read_text(encoding="utf-8")

    with psycopg.connect(settings.database_url.get_secret_value()) as conexion:
        conexion.execute(sql, prepare=False)
        conexion.execute(sql, prepare=False)

    logger.info("Migración aplicada dos veces correctamente")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
