#!/usr/bin/env sh
exec xdg-open "${WEATHER_LOCATION_URL:-https://open-meteo.com/}"
