# Bot de Discord para jugar Damas (Checkers)

Este proyecto incluye un bot de Discord en Python para jugar damas en canales del servidor.

## Funcionalidades

- Crear una partida entre 2 usuarios.
- Ver el tablero en texto (con emojis).
- Mover piezas con formato `A3 B4`.
- Validación de turnos y movimientos legales.
- Capturas simples.
- Promoción automática a dama (`👑`).
- Detección de ganador cuando un jugador se queda sin piezas.

## Requisitos

- Python 3.10+
- Un bot de Discord con token.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración

Exporta tu token:

```bash
export DISCORD_TOKEN="tu_token_aqui"
```

## Ejecución

```bash
python bot.py
```

## Comandos

- `!damas_nueva @jugador` → crea una nueva partida en el canal.
- `!damas_tablero` → muestra el estado actual del tablero.
- `!damas_mover A3 B4` → realiza un movimiento.
- `!damas_rendirse` → el jugador actual se rinde.

## Notas

- Solo se admite una partida activa por canal.
- Este MVP implementa las reglas principales de damas con capturas simples (sin encadenamiento obligatorio).
