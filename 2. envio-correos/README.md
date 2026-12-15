# Envío de correos desde Excel (macro VBA + Outlook)

Plantilla de Excel con una macro que envía correos por Outlook al presionar un botón.

| Archivo | Contenido |
|---------|-----------|
| `Envio de correos.xlsx` | Plantilla: hoja `Envios` (lista de destinatarios) y hoja `Instrucciones`. |
| `EnvioCorreos.bas` | Módulo VBA con las macros `EnviarCorreos` y `LimpiarEstados`. |

## Qué hace

- Recorre la hoja `Envios` desde la fila 7 y arma un correo por fila: Nombre, Correo (Para), CC, Asunto, Mensaje y Adjuntos.
- `{Nombre}` en el Asunto o el Mensaje se reemplaza por el nombre de cada fila.
- **Modo** (celda `C3`):
  - `Mostrar`: abre cada correo en Outlook para revisarlo, sin enviarlo.
  - `Enviar`: los envía directo, después de pedir confirmación.
- Escribe el **Estado** (`Enviado`, `Mostrado` o `Error: ...`) y la **Fecha/Hora** en cada fila. Las filas que ya dicen `Enviado` se saltan, así no hay envíos duplicados.
- Antes de enviar revisa que el correo tenga `@` y que los adjuntos existan. Los adjuntos van con ruta completa y, si son varios, separados por `;`.
- Usa la firma predeterminada de Outlook.
- `LimpiarEstados` borra los estados para poder reenviar a toda la lista.

## Cómo activarla (una sola vez)

1. Abre `Envio de correos.xlsx` y guárdalo como **Libro de Excel habilitado para macros (`.xlsm`)**.
2. `Alt + F11` → Archivo → **Importar archivo...** → `EnvioCorreos.bas`.
3. Desarrollador → Insertar → **Botón (Control de formulario)**, dibújalo y asígnale la macro `EnviarCorreos`.
   Si no ves la pestaña Desarrollador: Archivo → Opciones → Personalizar cinta → marca *Desarrollador*.
4. Prueba primero en modo `Mostrar`.

## Requisitos

- Excel para Windows con **Outlook de escritorio** configurado. No funciona con Outlook web ni con Gmail.
- Las macros deben estar habilitadas. En equipos corporativos puede que TI las bloquee.
- `EnvioCorreos.bas` está guardado en Windows-1252 con saltos de línea CRLF para que los acentos se importen bien en el editor de VBA.
