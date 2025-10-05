import Dashboard from "./features/dashboard/Dashboard";
import styles from "./App.module.css";

const App = () => {
  return (
    <div className={styles.appShell}>
      <header className={styles.header}>
        <div>
          <h1>Мониторинг телеметрии</h1>
          <p>ESP32 / Arduino → FastAPI → PostgreSQL</p>
        </div>
        <span className={styles.version}>v{__APP_VERSION__}</span>
      </header>
      <main className={styles.main}>
        <Dashboard />
      </main>
      <footer className={styles.footer}>
        <p>© {new Date().getFullYear()} Проект телеметрии. Данные обновляются каждые 15 секунд.</p>
      </footer>
    </div>
  );
};

export default App;
