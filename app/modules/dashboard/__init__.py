"""Módulo «dashboard»: orquestación de las métricas de la Home (spec 005).

No posee datos propios (no tiene ``models.py`` ni ``repository.py``): compone las
tarjetas de métrica de la Home leyendo del dominio propiedades. Ingresos y
vencidos quedan no operativos hasta que exista un dominio de rentas/pagos.
"""
