<<<<<<< HEAD
# ATM Finder

ATM Finder is a Django application for browsing ATM locations, checking reported service and cash availability, and finding nearby machines on a map. ATM records can be managed through Django Admin or retrieved through a small JSON API.

## Features

- Search by bank name or location.
- Filter ATMs by service and cash availability.
- Sort results by distance using your browser location.
- View ATM locations on a Leaflet map with OpenStreetMap tiles.
- Manage ATM records through Django Admin.
- Retrieve ATM data from JSON endpoints.

## Requirements

- Python 3.10 or newer.
- An internet connection to load the map libraries and map tiles.

## Run locally

Create and activate a virtual environment, then install the dependencies:

```shell
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```shell
source .venv/bin/activate
```

Install Django and initialize the local database:

```shell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/> to browse the directory. Sign in at <http://127.0.0.1:8000/admin/> to add ATM records. The directory starts empty until you add records. Enter coordinates as decimal degrees; latitude must be between -90 and 90, and longitude between -180 and 180.

Browser location works on localhost and secure HTTPS sites. If location permission is declined or unavailable, search and filters continue to work.

## JSON API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/atms/` | List ATMs. |
| `GET` | `/api/atms/<id>/` | Retrieve one ATM. Returns `404` if the ID does not exist. |

The list endpoint accepts these query parameters:

| Parameter | Values | Description |
| --- | --- | --- |
| `q` | Text | Searches bank names and locations. |
| `status` | `all`, `available`, `no_cash`, `out_of_service` | `available` means working with cash; `no_cash` means working without cash; `out_of_service` means not working. Defaults to `all`. |
| `lat` and `lng` | Decimal coordinates | When both are valid, sorts by distance and includes `distance_km` in each result. |

Example requests:

```text
GET /api/atms/?q=central&status=available
GET /api/atms/?lat=27.7172&lng=85.3240
GET /api/atms/1/
```

The list response contains a `count` and a `results` array. Each result includes the ATM ID, bank, location, coordinates, reported service and cash status, and the date it was added. Distance is included when valid coordinates are supplied.

## Configuration

The app uses SQLite by default and reads deployment settings from environment variables:

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Private Django secret key. Required when `DJANGO_DEBUG=false`. |
| `DJANGO_DEBUG` | Enables debug mode. Defaults to `true` for local development; set to `false` in deployment. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames allowed to serve the app. Defaults to localhost addresses. |

For example, in PowerShell:

```powershell
$env:DJANGO_DEBUG = "false"
$env:DJANGO_SECRET_KEY = "replace-with-a-long-random-secret"
$env:DJANGO_ALLOWED_HOSTS = "example.com,www.example.com"
```

Use a private, randomly generated secret in deployment and keep it out of source control. Configure the production web server to serve Django's static files after running `python manage.py collectstatic`.

## Map attribution and usage

The map uses Leaflet and OpenStreetMap's standard tile service at `https://tile.openstreetmap.org/{z}/{x}/{y}.png`. The map displays OpenStreetMap attribution. Follow the [OpenStreetMap tile usage policy](https://operations.osmfoundation.org/policies/tiles/) when deploying or using the map. The ATM directory and detail pages remain usable if map resources are unavailable.

## Project structure

```text
atm_locator/       Django project settings and URL configuration
locator/           ATM model, views, admin, templates, and static assets
manage.py          Django management command entry point
requirements.txt   Python dependencies
```
=======
# AtmLocatorAPI
>>>>>>> 1973571881b8deab297e368fce4b73b6822134df
