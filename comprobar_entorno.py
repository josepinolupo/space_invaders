from pathlib import Path
import sys
import ipykernel
import pygame

print(f"Python: {sys.version.split()[0]}")
print(f"Intérprete: {sys.executable}")
print(f"Proyecto: {Path.cwd()}")
print(f"ipykernel: {ipykernel.__version__}")
print(f"pygame: {pygame.__version__}")
print("Prueba de commit a revertir")