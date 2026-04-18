import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import type { PublicLeadUiOptions } from "../api/types";
import { LeadForm } from "../components/LeadForm";

type UiLoadState = "loading" | "ready" | "error";

export function HomePage() {
  const [ui, setUi] = useState<PublicLeadUiOptions | null>(null);
  const [uiState, setUiState] = useState<UiLoadState>("loading");

  useEffect(() => {
    let cancelled = false;
    fetch("/api/public/lead-ui-options", { cache: "no-store" })
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.json() as Promise<PublicLeadUiOptions>;
      })
      .then((data) => {
        if (cancelled) return;
        setUi(data);
        setUiState("ready");
      })
      .catch(() => {
        if (!cancelled) {
          setUi(null);
          setUiState("error");
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="page page--client">
      <div className="orb-layer orb-layer--light" aria-hidden>
        <div className="orb orb--light" />
        <div className="orb orb--light" />
        <div className="orb orb--light" />
      </div>

      <header className="top-nav">
        <span className="top-nav__brand">Warm Leads</span>
        <Link className="top-nav__link" to="/admin">
          Панель команды
        </Link>
      </header>

      <section className="hero">
        <h1 className="hero__title">Сопровождаем рост вашего бизнеса</h1>
        <p className="hero__lead">
          Мы помогаем компаниям выстраивать маркетинг и продажи: от стратегии до внедрения. Работаем с
          тёплыми запросами — вы оставляете заявку, мы подбираем формат сотрудничества и связываемся с
          вами в удобное время.
        </p>
        <ul className="hero__list">
          <li>прозрачные условия и диапазон бюджета;</li>
          <li>учёт масштаба компании и срочности задачи;</li>
          <li>конфиденальная обработка данных.</li>
        </ul>
      </section>

      <div className="client-form-wrap">
        <h2 className="client-form-wrap__title">Оставить запрос</h2>
        <p className="client-form-wrap__sub">
          Заполните поля ниже — чем точнее описание, тем быстрее мы подготовим предложение. Виды услуг и
          варианты бюджета задаются в панели администратора.
        </p>
        {uiState === "loading" && (
          <p className="client-form-wrap__loading" role="status">
            Загрузка списка услуг и вариантов бюджета…
          </p>
        )}
        {uiState === "error" && (
          <p className="client-form-wrap__warn" role="alert">
            Не удалось загрузить список из панели администратора. Показаны варианты по умолчанию — проверьте доступность API{" "}
            <code>/api/public/lead-ui-options</code>.
          </p>
        )}
        {(uiState === "ready" || uiState === "error") && (
          <LeadForm variant="client" uiOptions={uiState === "ready" ? ui : null} />
        )}
      </div>
    </div>
  );
}
