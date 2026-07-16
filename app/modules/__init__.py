"""Módulos de dominio, organizados por feature (vertical slice).

Esta carpeta está vacía de forma deliberada: la spec 001 solo levanta el
esqueleto y no define dominio. El primer módulo llega con la spec 002.

Cada feature vivirá en ``app/modules/<feature>/`` y agrupará exactamente
``routes.py``, ``schemas.py``, ``models.py``, ``repository.py``,
``service.py``, ``templates/`` y ``tests/``. Está prohibido crear carpetas
globales por capa técnica fuera del módulo.
"""
