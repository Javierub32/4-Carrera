# PR5: A Thermostat for One Room — STAGE 1

**Nombre y apellidos:** __________________________  
**Fecha:** ____ / ____ / ______

## Procedimiento

Arranqué el broker Mosquitto, el suscriptor de la válvula, el termostato y el sensor, en ese orden. El sensor envió 100 lecturas de temperatura y después finalizó automáticamente.

## Resultados observados

- Lecturas impresas en el terminal C: **100**.
- Comandos impresos en el terminal B: **5**.

El sensor publicó las temperaturas en décimas de grado. El termostato recibió las 100 lecturas y envió cinco órdenes de cambio a la válvula a través del broker.

### Salida del terminal B

```text
building/floor2/valve/03 open
building/floor2/valve/03 close
building/floor2/valve/03 open
building/floor2/valve/03 close
building/floor2/valve/03 open
```

### Líneas del terminal C donde cambió la válvula

```text
read 200, the valve is closed
   the valve has been opened
read 216, the valve is open
   the valve has been closed
read 202, the valve is closed
   the valve has been opened
read 216, the valve is open
   the valve has been closed
read 200, the valve is closed
   the valve has been opened
```

## Explicación

La válvula empieza cerrada. Se abre cuando la temperatura baja de 20,5 °C y se cierra cuando supera 21,5 °C. La lectura muestra el estado anterior al cambio.

Los dos límites crean una banda de histéresis: entre ellos se mantiene el estado anterior. Así se evitan cambios continuos de la válvula ante pequeñas fluctuaciones de temperatura.
