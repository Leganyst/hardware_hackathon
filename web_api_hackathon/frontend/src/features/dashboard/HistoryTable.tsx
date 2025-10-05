import dayjs from "dayjs";
import styles from "./Dashboard.module.css";
import { ReadingDto } from "../../api/types";

interface Props {
  readings: ReadingDto[];
  unit?: string;
}

const HistoryTable = ({ readings, unit }: Props) => {
  if (!readings.length) {
    return <div className={styles.emptyState}>История ещё не поступала.</div>;
  }

  return (
    <div className={styles.tableBlock}>
      <h2 className={styles.blockTitle}>История последних значений</h2>
      <div style={{ overflowX: "auto" }}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th>Время (UTC)</th>
              <th>Значение</th>
            </tr>
          </thead>
          <tbody>
            {readings.map((item) => (
              <tr key={item.id}>
                <td>{dayjs(item.timestamp).format("YYYY-MM-DD HH:mm:ss")}</td>
                <td>
                  {item.value.toFixed(3)} {unit}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default HistoryTable;
