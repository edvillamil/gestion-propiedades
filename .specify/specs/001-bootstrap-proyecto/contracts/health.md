# Contrato: `GET /health`

**Spec**: [spec.md](../spec.md) | **Requisitos**: FR-007, FR-008, FR-009, FR-010

Verificación de salud de la aplicación y su base de datos. Destinado a monitores,
balanceadores y sondas de orquestación. Público, sin autenticación.

## Petición

```http
GET /health HTTP/1.1
```

Sin parámetros, sin cabeceras requeridas, sin cuerpo.

## Respuestas

### 200 OK — todo operativo

```json
{
  "status": "ok",
  "db": "ok"
}
```

`Content-Type: application/json`

### 503 Service Unavailable — base de datos inaccesible

```json
{
  "status": "error",
  "db": "error"
}
```

`Content-Type: application/json`

Se devuelve cuando el `SELECT 1` lanza excepción **o** vence el plazo de 3
segundos (D-004).

## Reglas del contrato

1. **El cuerpo tiene la misma forma en ambos casos** (FR-009). Es una decisión
   deliberada: un consumidor puede parsear la respuesta sin ramificar por código
   de estado. Por eso el 503 **no** se emite con `HTTPException`, que
   serializaría a `{"detail": ...}`.

2. **El fallo es detectable solo por el código de estado.** Un monitor que no lea
   el cuerpo debe poder actuar correctamente — motivo por el que se descartó
   devolver siempre `200` (ver sesión de clarificación).

3. **Ambos campos son enumerados cerrados**: `"ok"` o `"error"`. Ningún otro
   valor es válido. `{"status": "ok", "db": "error"}` no es alcanzable.

4. **La verificación es real** (FR-008): ejecuta `SELECT 1` asíncrono contra la
   base de datos. No consulta el estado del pool ni asume nada.

5. **El endpoint nunca devuelve 500.** Toda excepción al verificar se captura y
   se traduce a `503`. Un `500` desde este endpoint indicaría un defecto.

6. **Sin fuga de datos sensibles** (FR-009): el cuerpo jamás incluye la cadena de
   conexión, credenciales ni trazas. El detalle del fallo va al log, no a la
   respuesta.

## Comportamiento temporal

| Escenario | Plazo | Resultado |
|---|---|---|
| Base de datos sana | Responde en <1s (SC-002) | `200` |
| Base de datos rechaza la conexión | Inmediato | `503` |
| Base de datos acepta pero no responde | Vence a los 3s | `503` (dentro del margen de 5s de SC-002) |

El plazo de 3 segundos es lo que impide que la petición quede colgada, caso
límite que la spec enumera de forma explícita.

## Registro (D-005)

| Evento | Nivel | Contenido |
|---|---|---|
| Salud correcta | `DEBUG` | Sin datos adicionales |
| Salud fallida | `WARNING` | Tipo de excepción. **Nunca** la cadena de conexión |

El éxito se registra en `DEBUG` a propósito: un monitor sondea cada pocos
segundos y a nivel `INFO` inundaría el log justo cuando hay que leerlo.

## Cobertura de pruebas

Ambas ramas se ejercen de forma determinista sustituyendo la dependencia
`get_session` mediante `app.dependency_overrides` (D-010). La prueba **no**
requiere base de datos real.

| Prueba | Sustitución | Espera |
|---|---|---|
| Salud correcta | Sesión que resuelve `SELECT 1` | `200`, `{"status": "ok", "db": "ok"}` |
| Salud fallida | Sesión que lanza excepción | `503`, `{"status": "error", "db": "error"}` |
