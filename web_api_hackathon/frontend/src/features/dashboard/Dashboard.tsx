import { useCallback, useEffect, useMemo, useState } from "react";
import dayjs from "dayjs";

import styles from "./Dashboard.module.css";
import SensorCards from "./SensorCards";
import HistoryChart from "./HistoryChart";
import HistoryTable from "./HistoryTable";
import { fetchReadings, fetchSensors, fetchSummary } from "../../api/endpoints";
import { ReadingDto, SensorDto, SensorPointDto } from "../../api/types";
import { usePolling } from "../../hooks/usePolling";

const POLLING_INTERVAL_MS = 15_000;

const rangeOptions = [6, 12, 24, 48];

const Dashboard = () => {
  const [sensors, setSensors] = useState<SensorDto[]>([]);
  const [summary, setSummary] = useState<SensorPointDto[]>([]);
  const [selectedSensor, setSelectedSensor] = useState<string | undefined>();
  const [history, setHistory] = useState<ReadingDto[]>([]);
  const [rangeHours, setRangeHours] = useState<number>(24);
  const [loadingSummary, setLoadingSummary] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadSensors = useCallback(async () => {
    try {
      const data = await fetchSensors();
      setSensors(data);
    } catch (err) {
      console.error("Не удалось загрузить список датчиков", err);
      setError("Ошибка загрузки списка датчиков");
    }
  }, []);

  const loadSummary = useCallback(async (hours: number) => {
    setLoadingSummary(true);
    try {
      const data = await fetchSummary(hours);
      setSummary(data);
      setSelectedSensor((prev) => {
        if (prev) {
          return prev;
        }
        return data.at(0)?.sensor_slug;
      });
      setError(null);
    } catch (err) {
      console.error("Не удалось загрузить сводку", err);
      setError("Ошибка загрузки сводки");
    } finally {
      setLoadingSummary(false);
    }
  }, []);

  const loadHistory = useCallback(async (slug: string) => {
    setLoadingHistory(true);
    try {
      const data = await fetchReadings(slug, 200, "asc");
      setHistory(data);
      setError(null);
    } catch (err) {
      console.error("Не удалось загрузить историю", err);
      setError("Ошибка загрузки истории");
    } finally {
      setLoadingHistory(false);
    }
  }, []);

  useEffect(() => {
    loadSensors();
  }, [loadSensors]);

  useEffect(() => {
    loadSummary(rangeHours);
  }, [loadSummary, rangeHours]);

  useEffect(() => {
    if (selectedSensor) {
      loadHistory(selectedSensor);
    }
  }, [selectedSensor, loadHistory]);

  usePolling(() => {
    loadSummary(rangeHours);
    if (selectedSensor) {
      loadHistory(selectedSensor);
    }
  }, POLLING_INTERVAL_MS);

  const currentUnit = useMemo(() => {
    const card = summary.find((item) => item.sensor_slug === selectedSensor);
    return card?.unit;
  }, [summary, selectedSensor]);

  const lastUpdated = useMemo(() => {
    if (!summary.length) {
      return "—";
    }
    const timestamps = summary
      .map((item) => item.last_timestamp)
      .filter((value): value is string => Boolean(value))
      .sort();
    const latest = timestamps.at(-1);
    return latest ? dayjs(latest).format("YYYY-MM-DD HH:mm:ss") : "—";
  }, [summary]);

  return (
    <div className={styles.wrapper}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h2 style={{ margin: 0 }}>Общая сводка</h2>
          <p style={{ margin: "0.25rem 0", color: "#94a3b8" }}>
            Обновлено: {lastUpdated} · Диапазон: {rangeHours} ч · Датчиков: {sensors.length}
          </p>
        </div>
        <div className={styles.selector}>
          {rangeOptions.map((option) => (
            <button
              key={option}
              type="button"
              className={option === rangeHours ? "active" : ""}
              onClick={() => setRangeHours(option)}
            >
              {option} ч
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div
          style={{
            background: "rgba(248, 113, 113, 0.15)",
            border: "1px solid rgba(248, 113, 113, 0.4)",
            padding: "0.85rem 1.2rem",
            borderRadius: 12,
          }}
        >
          {error}
        </div>
      )}

      {loadingSummary ? (
        <div className={styles.emptyState}>Загрузка сводки…</div>
      ) : (
        <SensorCards summary={summary} onSelect={setSelectedSensor} selectedSlug={selectedSensor} />
      )}

      <div className={styles.chartBlock}>
        <div className={styles.cardHeader}>
          <h2 className={styles.blockTitle}>График {selectedSensor ?? "—"}</h2>
          <span style={{ color: "#64748b" }}>
            {loadingHistory ? "Обновление…" : `${history.length} точек`}
          </span>
        </div>
        <HistoryChart readings={history} unit={currentUnit} />
      </div>

      <HistoryTable readings={[...history].reverse()} unit={currentUnit} />
    </div>
  );
};

export default Dashboard;
