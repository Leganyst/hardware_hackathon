import styles from "./Dashboard.module.css";
import { SensorPointDto } from "../../api/types";

interface Props {
  summary: SensorPointDto[];
  onSelect: (slug: string) => void;
  selectedSlug?: string;
}

const formatValue = (value: number | null, unit: string) => {
  if (value === null || Number.isNaN(value)) {
    return "—";
  }
  return `${value.toFixed(2)} ${unit}`;
};

const SensorCards = ({ summary, selectedSlug, onSelect }: Props) => {
  if (!summary.length) {
    return <div className={styles.emptyState}>Пока нет зарегистрированных датчиков.</div>;
  }

  return (
    <div className={styles.topRow}>
      {summary.map((item) => {
        const isActive = selectedSlug === item.sensor_slug;
        return (
          <button
            key={item.sensor_id}
            type="button"
            className={styles.card}
            style={{
              borderColor: isActive ? "rgba(56, 189, 248, 0.6)" : "rgba(148, 163, 184, 0.2)",
              background: isActive ? "rgba(30, 64, 175, 0.32)" : "rgba(15, 23, 42, 0.8)",
            }}
            onClick={() => onSelect(item.sensor_slug)}
          >
            <div className={styles.cardHeader}>
              <h3 className={styles.cardTitle}>{item.sensor_name}</h3>
              <span>{item.samples} измер.</span>
            </div>
            <div className={styles.value}>{formatValue(item.last_value, item.unit)}</div>
            <div className={styles.minmax}>
              <span>min: {formatValue(item.min_value, item.unit)}</span>
              <span>max: {formatValue(item.max_value, item.unit)}</span>
            </div>
          </button>
        );
      })}
    </div>
  );
};

export default SensorCards;
