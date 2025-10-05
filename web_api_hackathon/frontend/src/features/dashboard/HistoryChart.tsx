import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import dayjs from "dayjs";
import styles from "./Dashboard.module.css";
import { ReadingDto } from "../../api/types";

interface Props {
  readings: ReadingDto[];
  unit?: string;
}

const formatTimestamp = (iso: string) => dayjs(iso).format("HH:mm:ss");

const HistoryChart = ({ readings, unit }: Props) => {
  if (!readings.length) {
    return <div className={styles.emptyState}>Нет данных для отображения графика.</div>;
  }

  const data = readings.map((item) => ({
    ...item,
    value: Number(item.value.toFixed(3)),
    timeLabel: formatTimestamp(item.timestamp),
  }));

  return (
    <ResponsiveContainer width="100%" height={320}>
      <LineChart data={data} margin={{ top: 16, right: 24, left: 0, bottom: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.3)" />
        <XAxis dataKey="timeLabel" stroke="#94a3b8" />
        <YAxis stroke="#94a3b8" domain={["auto", "auto"]} />
        <Tooltip
          contentStyle={{
            backgroundColor: "#0f172a",
            border: "1px solid rgba(148,163,184,0.4)",
            borderRadius: 12,
          }}
          formatter={(value: number) => [`${value}${unit ? ` ${unit}` : ""}`, "Значение"]}
          labelFormatter={(label: string) => `Время: ${label}`}
        />
        <Line
          type="monotone"
          dataKey="value"
          stroke="#38bdf8"
          strokeWidth={2}
          dot={false}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
};

export default HistoryChart;
