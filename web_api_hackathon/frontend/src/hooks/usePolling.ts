import { useCallback, useEffect, useRef } from "react";

/**
 * Хук периодического обновления.
 */
export const usePolling = (callback: () => void, intervalMs: number) => {
  const savedCallback = useRef(callback);

  useEffect(() => {
    savedCallback.current = callback;
  }, [callback]);

  useEffect(() => {
    if (!intervalMs) {
      return () => undefined;
    }
    const tick = () => savedCallback.current();
    const id = setInterval(tick, intervalMs);
    return () => clearInterval(id);
  }, [intervalMs]);
};
