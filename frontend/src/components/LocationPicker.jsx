import { useLanguage } from "../i18n/LanguageProvider";
import { useEffect, useRef } from 'react';
import L from 'leaflet';
import { addOsmTiles } from '../services/mapTiles';

export default function LocationPicker({ coordinates, onSelect }) {
  const { t } = useLanguage();
  const container = useRef(null);
  const map = useRef(null);
  const marker = useRef(null);
  const latitude = coordinates?.latitude;
  const longitude = coordinates?.longitude;

  useEffect(() => {
    const instance = L.map(container.current, { worldCopyJump: true }).setView([28.83, 77.54], 12);
    addOsmTiles(instance);
    map.current = instance;
    marker.current = L.circleMarker([28.83, 77.54], { radius: 8, color: '#1c503c', fillOpacity: 0.7 });
    return () => instance.remove();
  }, []);

  useEffect(() => {
    const instance = map.current;
    function selectPoint({ latlng }) {
      const { lat, lng } = latlng.wrap();
      onSelect({ latitude: lat, longitude: lng });
    }
    instance.on('click', selectPoint);
    return () => instance.off('click', selectPoint);
  }, [onSelect]);

  useEffect(() => {
    if (typeof latitude !== 'number' || typeof longitude !== 'number') return;
    marker.current.setLatLng([latitude, longitude]).addTo(map.current);
    map.current.setView([latitude, longitude], 16);
  }, [latitude, longitude]);

  return <div className="civic-pin-map" ref={container} aria-label={t("Click the map to place the issue pin")} />;
}
