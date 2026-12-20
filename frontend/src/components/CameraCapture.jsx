import { useEffect, useRef, useState } from 'react';
import { Camera, RotateCcw, X } from 'lucide-react';

export default function CameraCapture({ onConfirm, onClose, t = text => text }) {
  const video = useRef(null);
  const stream = useRef(null);
  const generation = useRef(0);
  const [facing, setFacing] = useState('environment');
  const [photo, setPhoto] = useState(null);
  const [error, setError] = useState('');
  const [ready, setReady] = useState(false);
  const [loading, setLoading] = useState(true);
  const [capturing, setCapturing] = useState(false);
  const [canSwitch, setCanSwitch] = useState(false);

  function stop() {
    stream.current?.getTracks().forEach(track => track.stop());
    stream.current = null;
  }

  useEffect(() => {
    if (photo) return;
    const request = ++generation.current;
    let cancelled = false;
    let acquired;
    async function start() {
      try {
        if (!navigator.mediaDevices?.getUserMedia) throw new Error('unavailable');
        acquired = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: { ideal: facing } }, audio: false,
        });
        if (cancelled || generation.current !== request) {
          acquired.getTracks().forEach(track => track.stop());
          return;
        }
        stream.current = acquired;
        for (const track of acquired.getVideoTracks()) {
          track.addEventListener('ended', () => {
            if (cancelled || generation.current !== request || stream.current !== acquired) return;
            stop();
            setReady(false);
            setLoading(false);
            setCapturing(false);
            setError('Camera unavailable. You can upload a photo instead.');
          });
        }
        video.current.srcObject = acquired;
        await video.current.play();
        if (cancelled || stream.current !== acquired) return;
        setReady(true);
        setLoading(false);
        const devices = await navigator.mediaDevices.enumerateDevices().catch(() => []);
        if (!cancelled) setCanSwitch(devices.filter(device => device.kind === 'videoinput').length > 1);
      } catch (err) {
        if (!cancelled) {
          stop();
          setReady(false);
          setError(err.name === 'NotAllowedError' ? 'Camera permission was denied. You can upload a photo instead.' : 'Camera unavailable. You can upload a photo instead.');
          setLoading(false);
        }
      }
    }
    start();
    return () => {
      cancelled = true;
      if (acquired) acquired.getTracks().forEach(track => track.stop());
    };
  }, [facing, photo]);

  useEffect(() => {
    return () => { if (photo) URL.revokeObjectURL(photo.url); };
  }, [photo]);

  useEffect(() => {
    function closeWhenHidden() {
      if (document.hidden && !photo) onClose();
    }
    document.addEventListener('visibilitychange', closeWhenHidden);
    return () => document.removeEventListener('visibilitychange', closeWhenHidden);
  }, [onClose, photo]);

  // Invalidate asynchronous canvas callbacks on unmount or camera change.
  useEffect(() => {
    const token = generation;
    return () => { token.current++; };
  }, [facing, photo]);

  function capture() {
    const source = video.current;
    if (!ready || capturing || !source?.videoWidth || !source.videoHeight) return;
    setCapturing(true);
    const canvas = document.createElement('canvas');
    const scale = Math.min(1, Math.sqrt(16000000 / (source.videoWidth * source.videoHeight)));
    canvas.width = Math.floor(source.videoWidth * scale);
    canvas.height = Math.floor(source.videoHeight * scale);
    const context = canvas.getContext('2d');
    if (!context) {
      setError('Unable to capture image. Try again.');
      setCapturing(false);
      return;
    }
    context.drawImage(source, 0, 0, canvas.width, canvas.height);
    const request = generation.current;
    canvas.toBlob(blob => {
      if (generation.current !== request) return;
      setCapturing(false);
      if (!blob) { setError('Unable to capture image. Try again.'); return; }
      stop();
      setReady(false);
      setPhoto({ file: new File([blob], 'camera-capture.jpg', { type: 'image/jpeg' }), url: URL.createObjectURL(blob) });
    }, 'image/jpeg', 0.95);
  }

  function restart(nextFacing = facing) {
    setReady(false);
    setError('');
    setCapturing(false);
    setLoading(true);
    setFacing(nextFacing);
    setPhoto(null);
  }

  return <section className="camera-capture" aria-label={t('Camera capture')}>
    {photo ? <img src={photo.url} alt={t('Captured photograph')} /> :
      <video ref={video} autoPlay muted playsInline aria-label={t('Live camera preview')} />}
    {loading && !photo && <p role="status">{t('Opening camera…')}</p>}
    {capturing && <p role="status">{t('Camera capture is in progress.')}</p>}
    {error && <p role="alert">{t(error)}</p>}
    <p>{t('Your photo is uploaded for AI inspection only after you confirm.')}</p>
    <div className="action-row">
      {photo ? <>
        <button type="button" className="primary-button" onClick={() => onConfirm(photo.file)}>{t('Confirm and inspect')}</button>
        <button type="button" className="secondary-button" onClick={() => restart()}><RotateCcw size={16}/>{t('Retake')}</button>
      </> : <>
        <button type="button" className="primary-button" disabled={!ready || capturing} onClick={capture}><Camera size={18}/>{t('Capture photo')}</button>
        {canSwitch && <button type="button" className="secondary-button" disabled={loading || !!error || capturing} onClick={() => restart(facing === 'environment' ? 'user' : 'environment')}>{t('Switch camera')}</button>}
      </>}
      <button type="button" className="secondary-button" onClick={onClose}><X size={16}/>{t('Cancel')}</button>
    </div>
  </section>;
}
