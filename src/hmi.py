"""HMI: consulta el proceso cada segundo (tráfico legítimo)."""
import time
from pymodbus.client import ModbusTcpClient

cliente = ModbusTcpClient("172.28.0.10")
while True:
    r = cliente.read_holding_registers(0, 3, slave=1)
    if not r.isError():
        print("nivel=%d%% bomba=%d limite=%d%%" % tuple(r.registers), flush=True)
    time.sleep(1)
