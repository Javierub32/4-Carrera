# PR5: A Thermostat for One Room — STAGE 2

**Nombre y apellidos:** __________________________  
**Fecha:** ____ / ____ / ______

## Procedimiento

Utilicé una copia del termostato con los dos límites fijados en 210, es decir, 21,0 °C. Arranqué el sistema y el sensor publicó 100 lecturas de temperatura.

## Resultados observados

| Caso | Lecturas | Comandos de la válvula |
| --- | ---: | ---: |
| Stage 1: límites 205 y 215 | 100 | 5 |
| Stage 2: ambos límites en 210 | 100 | 11 |

En el Stage 2, el termostato imprimió las 100 lecturas y el suscriptor recibió 11 comandos: seis aperturas y cinco cierres. La válvula terminó abierta.

## Explicación

Al ser iguales los límites, desaparece la banda de histéresis. Las fluctuaciones alrededor de 21,0 °C provocan cambios más frecuentes: en esta ejecución hubo 11 órdenes frente a las 5 anteriores.

Por ejemplo, las lecturas 208, 212 y 206 hicieron que la válvula se abriera, se cerrara y volviera a abrirse. Son pequeñas variaciones a ambos lados del límite.

La válvula se abre por debajo de 210 y se cierra por encima. Cuando la lectura es exactamente 210, mantiene su estado porque las comparaciones son estrictas.

En una válvula real, estos cambios frecuentes aumentarían el desgaste del motor y del mecanismo, además del consumo asociado a los movimientos y las necesidades de mantenimiento.

Las dos ejecuciones utilizaron lecturas distintas porque el sensor introduce variaciones aleatorias. Por ello, los recuentos corresponden a estas pruebas y pueden cambiar en otra ejecución.
