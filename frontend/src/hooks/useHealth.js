import { useEffect, useState } from 'react';
import { fetchHealth } from '../api/client';

export function useHealth() {
  const [status, setStatus] = useState('loading');
  const [data, setData] = useState(null);

  useEffect(() => {
    let active = true;

    fetchHealth()
      .then((payload) => {
        if (!active) return;
        setData(payload);
        setStatus('connected');
      })
      .catch(() => {
        if (!active) return;
        setData(null);
        setStatus('error');
      });

    return () => {
      active = false;
    };
  }, []);

  return { status, data };
}
