"""PLC simulado. Registros: 0 nivel (%), 1 bomba (0/1), 2 límite alto (%)."""
import asyncio
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
from pymodbus.server import StartAsyncTcpServer

datos = ModbusSlaveContext(hr=ModbusSequentialDataBlock(0, [0] * 10))

async def proceso():
    nivel, bomba = 50, 1
    datos.setValues(3, 2, [70])
    while True:
        if nivel >= datos.getValues(3, 2, 1)[0]:
            bomba = 0
        elif nivel <= 30:
            bomba = 1
        nivel = max(0, min(100, nivel + (3 if bomba else -2)))
        datos.setValues(3, 0, [nivel, bomba])
        await asyncio.sleep(1)

async def main():
    tarea = asyncio.create_task(proceso())
    await StartAsyncTcpServer(context=ModbusServerContext(slaves=datos, single=True), address=("0.0.0.0", 502))

asyncio.run(main())
