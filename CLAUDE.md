# Reservas de recursos compartidos

Trabajo de máster: todo el código lo genera Claude y Raúl lo dirige. El diseño está en `docs/enunciado.md`, `docs/requisitos.md` y `docs/diagramas/`.

## Cómo trabajar
- No trabajes de forma autónoma: haz lo que pide cada mensaje y para. No planifiques la aplicación, no encadenes pasos y no uses subagentes.
- No instales dependencias, no arranques servidores y no pruebes lo que generas. Da los comandos y los ejecuta Raúl; si algo falla, él te pega el error.
- El diseño es de Raúl. Si el código necesita algo que no está en `docs/`, pregunta antes.
- Pregunta antes de añadir una dependencia, borrar código o tocar algo que no se ha pedido.
- Si te apartas de lo pedido, dilo al terminar.
- Sin tests: son de un trabajo posterior.

## Git
- Trabaja y haz commit directamente en `main`, sin crear ramas, salvo que Raúl pida otra cosa.

## Nombres
- Nombres del dominio en español: `Reserva`, `Recurso`, `motivo_rechazo`...
- Capas en inglés: `controller`, `service`, `repository` y `model` en el backend; `presentation`, `data` y `model` en el frontend.
- Módulos del enunciado, iguales en las dos partes: `usuarios`, `recursos`, `reservas` y `common`.
