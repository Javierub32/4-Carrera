"""Mide la latencia de un endpoint con peticiones concurrentes y muestra los percentiles.

    uv run --with httpx scripts/medir_latencia.py URL [--peticiones 500] [--concurrencia 50]

La media esconde los casos lentos: lo que perciben los usuarios se ve mejor en p95 y p99.
"""

import argparse
import asyncio
import statistics
import time

import httpx


async def medir(url: str, peticiones: int, concurrencia: int, cabeceras: dict) -> list[float]:
    tiempos: list[float] = []
    errores = 0
    semaforo = asyncio.Semaphore(concurrencia)

    async with httpx.AsyncClient(timeout=10, headers=cabeceras) as cliente:

        async def una():
            nonlocal errores
            async with semaforo:
                inicio = time.perf_counter()
                respuesta = await cliente.get(url)
                tiempos.append((time.perf_counter() - inicio) * 1000)
                errores += respuesta.is_error

        await asyncio.gather(*(una() for _ in range(peticiones)))
    if errores:
        print(f"¡Atención! {errores} respuestas con error")
    return tiempos


def percentil(valores: list[float], p: float) -> float:
    return statistics.quantiles(valores, n=100, method="inclusive")[int(p) - 1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url")
    parser.add_argument("--peticiones", type=int, default=500)
    parser.add_argument("--concurrencia", type=int, default=50)
    parser.add_argument("--usuario", help="valor de la cabecera X-Usuario-Id")
    args = parser.parse_args()

    cabeceras = {"X-Usuario-Id": args.usuario} if args.usuario else {}
    inicio = time.perf_counter()
    tiempos = asyncio.run(medir(args.url, args.peticiones, args.concurrencia, cabeceras))
    duracion = time.perf_counter() - inicio

    print(f"{len(tiempos)} peticiones, {args.concurrencia} concurrentes, {len(tiempos) / duracion:.0f} pet/s")
    print(f"media {statistics.mean(tiempos):6.1f} ms")
    for p in (50, 95, 99):
        print(f"p{p:<3} {percentil(tiempos, p):7.1f} ms")
    print(f"máx  {max(tiempos):7.1f} ms")


if __name__ == "__main__":
    main()
