# incident data api

IncidentStreamAPI is a real‑time incident data API that aggregates local accident, disaster, and emergency reports from public data feeds. It delivers the information through easy‑to‑use webhooks and interactive maps, enabling security and logistics apps to react instantly to emerging situations.

## Problem

Developers building security or logistics applications often spend countless hours stitching together disparate public feeds, normalizing formats, and building custom mapping layers. The lack of a unified, real‑time source means delayed response times, higher development costs, and inconsistent data quality.

## Solution

IncidentStreamAPI provides a single, reliable endpoint that continuously pulls incident reports from multiple public sources, normalizes them into GeoJSON, and pushes updates via webhooks. Integrated interactive maps let developers visualize incidents instantly, while the API’s consistent schema simplifies integration into any security or logistics workflow.

## Who is it for

- **Security app developers** who need up‑to‑date incident alerts to protect personnel and assets.  
- **Logistics platforms** that must reroute shipments around accidents or natural disasters.  
- **Emergency response tools** that require a live feed of incidents for situational awareness.  

## Features

- **Real‑time incident aggregation** from dozens of public data feeds.  
- **Webhook notifications** for new or updated incidents, configurable per geographic area.  
- **Interactive map endpoint** delivering customizable GeoJSON layers for easy front‑end integration.  
- **Health check** (`/health`) to monitor service status.  
- **Demo endpoint** showcasing incident data and map rendering.  
- **Docker support** for quick deployment in any environment.  

## Use cases

- A security app receives a webhook when a nearby accident is reported, automatically alerting on‑site guards and adjusting patrol routes.  
- A logistics company queries the API to avoid routes impacted by floods, updating driver navigation in real time.  
- An emergency response dashboard displays an interactive map of ongoing incidents, helping coordinators allocate resources efficiently.  

## Installation and configuration

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

For Docker deployment:

```bash
docker build -t app .
docker run -p 8000:8000 app
```

## Usage examples

**Health check**

```bash
curl http://localhost:8000/health
```

**Fetch recent incidents (demo endpoint)**

```bash
curl http://localhost:8000/api/v1/incidents?limit=10
```

**Subscribe to webhook**

Send a POST request to `/webhooks/subscribe` with a JSON payload:

```json
{
  "url": "https://myapp.com/webhook",
  "region": {
    "type": "Polygon",
    "coordinates": [[[ -122.5, 37.7 ], [ -122.3, 37.7 ], [ -122.3, 37.9 ], [ -122.5, 37.9 ], [ -122.5, 37.7 ]]]
  }
}
```

**Render interactive map**

Include the map script in your front end and point it to the `/map` endpoint, which returns GeoJSON ready for libraries like Leaflet or Mapbox.

## Limitations

- The API relies on publicly available feeds; coverage depends on the data providers’ update frequency.  
- Webhook delivery is best‑effort; occasional retries may be needed for transient network issues.  
- Custom data enrichment (e.g., predictive analytics) must be implemented by the consuming application.  

## Next steps

- Expand source coverage to include additional regional emergency services.  
- Add authentication and rate‑limiting options for enterprise customers.  
- Provide SDKs for popular languages to streamline integration.
