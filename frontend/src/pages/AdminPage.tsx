import { Link } from "react-router-dom";
import { LeadForm } from "../components/LeadForm";

export function AdminPage() {
  return (
    <div className="page page--admin">
      <div className="orb-layer orb-layer--light" aria-hidden>
        <div className="orb orb--light" />
        <div className="orb orb--light" />
      </div>

      <header className="top-nav top-nav--admin">
        <Link className="top-nav__link top-nav__link--back" to="/">
          ← На сайт для клиентов
        </Link>
        <span className="top-nav__brand">Warm Leads</span>
      </header>

      <div className="admin-shell">
        <header className="admin-header">
          <h1 className="admin-header__title">Панель настроек</h1>
          <p className="admin-header__sub">
            Тестовая и служебная отправка заявок и проверка полей API. Позже здесь появится авторизация.
          </p>
        </header>

        <LeadForm variant="admin" />
      </div>
    </div>
  );
}
