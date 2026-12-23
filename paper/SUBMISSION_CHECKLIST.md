# Lista de comprobación antes de enviar

## Solo puede hacerlo una persona

- [ ] **Autoría:** nombres, orden, afiliaciones y ORCID (marcador en `main.tex`).
- [ ] **Declaraciones:** financiación, conflictos de interés y uso de IA según la política de la revista (marcador en `sections/09_discussion.tex`). El texto, las pruebas, el código y la formalización se han elaborado con asistencia de IA.
- [ ] **Revisión humana de las demostraciones.** Lean cubre solo una parte (Apéndice C). Prioridad: Teorema 4.2, Lema A.1, Corolario 3.5(d) y Teorema 7.1(c).
- [ ] **Leer los originales que no se pudieron abrir** y confirmar la atribución:
  - Pinsker (1980); Donoho, Liu y MacGibbon (1990); Brown y Low (1996)
  - Krein y Nudel'man (1977), para citar números de teorema
  - Szegő (1975), Teorema 8.22.6: comprobar la numeración
  - Johns y Van Ryzin (1972); Karunamuni (1996) y Liang (2000), que no se citan todavía
  - García-Lechuz Sierra et al. (2024), completo
- [ ] **Búsqueda sistemática de precedentes** sobre Γ-minimax con momentos y funciones de Christoffel.
- [ ] **Licencia** del repositorio (`LICENSE`) y del manuscrito.
- [ ] **Condiciones de uso** de TabRepo y Syne Tune, si se redistribuye algo derivado.
- [ ] **Revista:** el artículo encaja mejor en una de teoría que en una aplicada (véase `REVIEWER_2_AUDIT.md`, §7). Adaptar la plantilla.
- [ ] **Relación con `BO_SINGULAR`:** decidir si se cita como trabajo previo de los mismos autores.

## Comprobado de forma automática

| Qué | Cómo repetirlo |
|---|---|
| **Todo lo que sigue, salvo recompilar Lean y Arb** | `python3 quality/gate.py` |
| Cifras, tablas, figuras y citas | `python paper/check_numbers.py` |
| Pruebas | `python -m pytest -q tests` |
| Lean sin `sorry` ni axiomas propios | `python3 quality/gate.py --lean` |
| Protocolo y código sin cambios | `sha256sum -c docs/PROTOCOL_EXPERIMENTS.sha256` |
| Certificados con Arb | `python experiments/e2_certificates.py` |

Los metadatos de la bibliografía se contrastaron con OpenAlex y arXiv, salvo Szegő (1975).
