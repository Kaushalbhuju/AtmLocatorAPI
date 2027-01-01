(() => {
  const readAtms = () => {
    const element = document.getElementById('atm-data');
    if (!element) return [];
    try {
      return JSON.parse(element.textContent);
    } catch {
      return [];
    }
  };

  const showMapMessage = (mapElement, message) => {
    const notice = document.createElement('div');
    notice.className = 'map-notice';
    notice.textContent = message;
    mapElement.append(notice);
  };

  const setupMap = () => {
    const mapElement = document.getElementById('atm-map');
    if (!mapElement) return;
    if (!mapElement.getClientRects().length) return;
    if (mapElement.dataset.initialized === 'true') return;
    if (!window.L) {
      showMapMessage(mapElement, 'The map could not load. The ATM list is still available.');
      mapElement.dataset.initialized = 'true';
      return;
    }

    const atms = readAtms().filter((atm) =>
      Number.isFinite(Number(atm.latitude)) && Number.isFinite(Number(atm.longitude))
      && Math.abs(Number(atm.latitude)) <= 90 && Math.abs(Number(atm.longitude)) <= 180
    );
    if (!atms.length) {
      showMapMessage(mapElement, 'No matching ATM locations to show on the map.');
      mapElement.dataset.initialized = 'true';
      return;
    }

    const map = window.L.map(mapElement, { scrollWheelZoom: false });
    mapElement.dataset.initialized = 'true';
    window.L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      referrerPolicy: 'strict-origin-when-cross-origin',
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);

    const markers = [];
    atms.forEach((atm) => {
      const ready = atm.is_functional && atm.has_cash;
      const color = ready ? '#28734f' : (atm.is_functional ? '#ad7928' : '#a34d49');
      const marker = window.L.circleMarker([Number(atm.latitude), Number(atm.longitude)], {
        radius: 8,
        color: '#fff',
        weight: 2,
        fillColor: color,
        fillOpacity: 1,
      });

      const popup = document.createElement('div');
      const title = document.createElement('div');
      title.className = 'popup-title';
      title.textContent = atm.bank_name;
      const address = document.createElement('p');
      address.className = 'popup-address';
      address.textContent = atm.location;
      const link = document.createElement('a');
      link.className = 'popup-link';
      link.href = `/atm/${encodeURIComponent(atm.id)}/`;
      link.textContent = 'View details →';
      popup.append(title, address, link);

      marker.bindPopup(popup).addTo(map);
      markers.push(marker);
    });

    const userLat = Number(mapElement.dataset.userLat);
    const userLng = Number(mapElement.dataset.userLng);
    if (mapElement.dataset.userLat !== '' && mapElement.dataset.userLng !== ''
      && Number.isFinite(userLat) && Number.isFinite(userLng)
      && Math.abs(userLat) <= 90 && Math.abs(userLng) <= 180) {
      const userMarker = window.L.circleMarker([userLat, userLng], {
        radius: 7,
        color: '#fff',
        weight: 2,
        fillColor: '#3978c5',
        fillOpacity: 1,
      }).bindPopup('Your location').addTo(map);
      markers.push(userMarker);
    }
    map.fitBounds(window.L.featureGroup(markers).getBounds().pad(0.15), { maxZoom: 14 });
  };

  const setupMobileMapToggle = () => {
    const button = document.getElementById('toggle-map');
    const mapPanel = document.getElementById('map-panel');
    if (!button || !mapPanel) return;

    const mobileViewport = window.matchMedia('(max-width: 760px)');
    const setExpanded = (expanded) => {
      mapPanel.classList.toggle('is-collapsed', !expanded);
      button.setAttribute('aria-expanded', String(expanded));
      button.textContent = expanded ? 'Hide map' : 'Show map';
      if (expanded) setupMap();
    };

    setExpanded(!mobileViewport.matches);
    mobileViewport.addEventListener('change', (event) => {
      setExpanded(!event.matches);
    });
    button.addEventListener('click', () => {
      setExpanded(button.getAttribute('aria-expanded') !== 'true');
    });
  };

  const setupGeolocation = () => {
    const button = document.getElementById('use-location');
    const form = document.getElementById('atm-search-form');
    const message = document.getElementById('location-message');
    if (!button || !form || !message) return;

    button.addEventListener('click', () => {
      if (!navigator.geolocation) {
        message.textContent = 'Location is not available in this browser.';
        return;
      }
      button.disabled = true;
      message.textContent = 'Getting your location…';
      navigator.geolocation.getCurrentPosition(
        (position) => {
          form.elements.lat.value = position.coords.latitude;
          form.elements.lng.value = position.coords.longitude;
          message.textContent = 'Sorting ATMs by distance…';
          form.requestSubmit();
        },
        () => {
          button.disabled = false;
          message.textContent = 'Location access was unavailable. Check your browser permission and try again.';
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 },
      );
    });
  };

  document.addEventListener('DOMContentLoaded', () => {
    setupMobileMapToggle();
    setupMap();
    setupGeolocation();
  });
})();
