# Secure Management

A flood safety website. Enter an Indian PIN code to see weather, rain risk, nearby hospitals and safety information.

**This is an independent project, not an official warning or rescue service. In an emergency call 112.**

## Features

- PIN code search and State, District, Mandal picker
- Rain risk (India Meteorological Department 24-hour rainfall classes) and a weather and river score (our own formula, not validated)
- Live weather and a district heavy-rain map
- Nearby hospitals with Google Maps directions
- Safety guide, helplines and emergency kit checklist
- On the computer running the server only: help requests, priority suggestion, report and action log

## Run

Needs Python 3. Nothing to install.

```bash
python3 secure_management.py
```

Open http://localhost:8000

## Host on Render

| Setting | Value |
|---|---|
| Build Command | `echo ok` |
| Start Command | `python3 secure_management.py` |
| Environment variable | `HOST` = `0.0.0.0` |

## Data sources

- Weather and river forecasts: [Open-Meteo.com](https://open-meteo.com) (free for non-commercial use, CC BY 4.0)
- Maps and hospitals: © OpenStreetMap contributors
- A PIN code table is built into the program

Data can be missing or wrong. No result means "unknown", not "safe".
