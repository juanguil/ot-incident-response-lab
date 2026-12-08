# Monitorización y respuesta a incidentes OT en una planta de tratamiento de agua

Laboratorio personal sobre un entorno simulado: se altera un parámetro de un PLC mediante Modbus/TCP, se detecta con Suricata y se gestiona la alerta desde una consola.

![Consola de alertas](docs/consola.png)

## Escenario
El PLC controla el nivel de un tanque: para la bomba al alcanzar el límite alto (70 %) y la arranca al bajar al 30 %. Un equipo no autorizado cambia ese límite a 120 %, con lo que la bomba no se detiene y el tanque llega al 100 %.

## Componentes
| Componente | IP | Función |
|---|---|---|
| PLC simulado | 172.28.0.10 | Control del tanque |
| HMI | 172.28.0.20 | Lectura del proceso |
| Consola | 172.28.0.30 | Alertas y estado de la investigación |
| Atacante | 172.28.0.66 | Escritura no autorizada |
| Suricata | Comparte la red del PLC | Detección pasiva |

```mermaid
flowchart LR
  HMI -- lectura --> PLC
  Atacante -- escritura --> PLC
  PLC -. tráfico .-> Suricata
  Suricata -. alertas .-> Consola
  Consola -- lectura --> PLC
```

## Ejecución
Requiere Docker Desktop o Docker Engine con Compose.

```bash
docker compose up -d --build
# Consola: http://localhost:8080
docker compose exec atacante python ataque.py
docker compose exec atacante python ataque.py --restaurar
docker compose down
```

## Detección
Las reglas (`rules/local.rules`) alertan de escrituras Modbus (funciones 6 y 16) hacia el PLC desde una IP distinta de la del HMI. El escenario se relaciona con las técnicas T0855 (Unauthorized Command Message) y T0836 (Modify Parameter) de MITRE ATT&CK for ICS.

## Limitaciones
- La detección depende de la IP de origen: no cubre un HMI comprometido ni la suplantación de su IP.
- No se vigilan otras funciones de escritura ni los valores del proceso.
- La consola no tiene autenticación y pierde los estados al reiniciarse.

Entorno aislado y con fines formativos.
