import { FormEvent, useMemo, useRef, useState } from "react";
import type { PublicLeadUiOptions } from "../api/types";
import { useBehaviorTracking } from "../useBehaviorTracking";

const FALLBACK: PublicLeadUiOptions = {
  service_types: [
    "Стратегия и позиционирование",
    "Маркетинг и лиды",
    "Продажи и воронка",
    "Аналитика и отчёты",
  ],
  budget_options: ["до 50 000 ₽", "50 000 – 150 000 ₽", "150 000 – 300 000 ₽", "свыше 300 000 ₽"],
  company_size_options: ["до 10 человек", "10–50 человек", "50–200 человек", "свыше 200 человек"],
  business_size_options: ["микробизнес", "малый бизнес", "средний бизнес", "крупный бизнес"],
  need_volume_options: ["точечная задача", "средний объём", "масштабный проект", "стратегический уровень"],
};

const ROLE_OPTIONS = [
  { value: "", label: "— выберите —" },
  { value: "employee", label: "Сотрудник" },
  { value: "manager", label: "Руководитель" },
];

const CONTACT_METHODS = [
  { value: "", label: "— выберите —" },
  { value: "phone", label: "Телефон" },
  { value: "telegram", label: "Telegram" },
  { value: "whatsapp", label: "WhatsApp" },
  { value: "email", label: "Email" },
];

export type LeadState = {
  first_name: string;
  last_name: string;
  patronymic: string;
  business_info: string;
  business_niche: string;
  company_size: string;
  business_size: string;
  task_volume: string;
  need_volume: string;
  role: string;
  task_type: string;
  product_interest: string;
  deadline_result: string;
  budget: string;
  preferred_contact_method: string;
  convenient_time: string;
  comments: string;
};

function normalizeUiOptions(raw: PublicLeadUiOptions | null | undefined): PublicLeadUiOptions {
  const o = raw ?? FALLBACK;
  if (!o.service_types?.length) return FALLBACK;
  return o;
}

function emptyLead(opts: PublicLeadUiOptions): LeadState {
  return {
    first_name: "",
    last_name: "",
    patronymic: "",
    business_info: "",
    business_niche: "",
    company_size: opts.company_size_options[0] ?? "",
    business_size: opts.business_size_options[0] ?? "",
    task_volume: "",
    need_volume: opts.need_volume_options[0] ?? "",
    role: "",
    task_type: "",
    product_interest: opts.service_types[0] ?? "",
    deadline_result: "",
    budget: opts.budget_options[0] ?? "",
    preferred_contact_method: "",
    convenient_time: "",
    comments: "",
  };
}

type LeadFormProps = {
  variant: "client" | "admin";
  uiOptions?: PublicLeadUiOptions | null;
};

export function LeadForm({ variant, uiOptions }: LeadFormProps) {
  const opts = useMemo(() => normalizeUiOptions(uiOptions), [uiOptions]);

  const [lead, setLead] = useState<LeadState>(() => emptyLead(normalizeUiOptions(uiOptions)));
  const [status, setStatus] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [message, setMessage] = useState("");

  const servicesDetailsRef = useRef<HTMLDetailsElement>(null);

  const { buildPayload } = useBehaviorTracking();

  const cardClass = variant === "client" ? "card card--client" : "card card--admin";
  const titleClass = variant === "client" ? "section-title" : "section-title section-title--admin";

  const update = (key: keyof LeadState, value: string) => {
    setLead((p) => ({ ...p, [key]: value }));
  };

  const pickService = (value: string) => {
    setLead((p) => ({ ...p, product_interest: value }));
    const d = servicesDetailsRef.current;
    if (d) d.open = false;
  };

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setStatus("loading");
    setMessage("");

    const body = {
      ...lead,
      patronymic: lead.patronymic.trim() || null,
      business_info: lead.business_info.trim() || null,
      business_niche: lead.business_niche.trim() || null,
      task_volume: lead.task_volume.trim() || null,
      role: lead.role.trim() || null,
      task_type: lead.task_type.trim() || null,
      product_interest: lead.product_interest.trim() || null,
      deadline_result: lead.deadline_result.trim() || null,
      preferred_contact_method: lead.preferred_contact_method.trim() || null,
      convenient_time: lead.convenient_time.trim() || null,
      comments: lead.comments.trim() || null,
    };

    try {
      const res = await fetch("/api/leads/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!res.ok) {
        const t = await res.text();
        throw new Error(t || `HTTP ${res.status}`);
      }
      const created = (await res.json()) as { id: number };

      const bh = await fetch("/api/lead-behavior/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(buildPayload(created.id)),
      });
      if (!bh.ok) {
        const t = await bh.text();
        throw new Error(`Заявка создана, но метрики не сохранились: ${t || bh.status}`);
      }

      setStatus("success");
      setMessage("Заявка успешно отправлена. Мы свяжемся с вами в удобное время.");
      setLead(emptyLead(opts));
    } catch (err) {
      setStatus("error");
      setMessage(err instanceof Error ? err.message : "Ошибка отправки");
    }
  };

  const selectOpts = (list: string[]) =>
    list.map((s) => (
      <option key={s} value={s}>
        {s}
      </option>
    ));

  return (
    <form className={`lead-form lead-form--${variant}`} onSubmit={onSubmit} id="lead-form">
      {variant === "client" && (
        <div className="lead-form__services">
          <label className="lead-form__services-heading" id="product_interest_label" htmlFor="product_interest">
            Вид услуги *
          </label>
          <div className="lead-form__services-bar">
            <details ref={servicesDetailsRef} className="menu-dropdown">
              <summary className="menu-dropdown__summary" aria-haspopup="listbox">
                Услуги
              </summary>
              <ul className="menu-dropdown__list">
                {opts.service_types.map((s) => (
                  <li key={s}>
                    <button
                      type="button"
                      className="menu-dropdown__item"
                      onClick={() => pickService(s)}
                    >
                      {s}
                    </button>
                  </li>
                ))}
              </ul>
            </details>
            <div className="menu-select-wrap">
              <select
                id="product_interest"
                className="menu-select"
                required
                value={lead.product_interest}
                onChange={(e) => update("product_interest", e.target.value)}
                aria-labelledby="product_interest_label"
              >
                {selectOpts(opts.service_types)}
              </select>
            </div>
          </div>
        </div>
      )}

      <section className={cardClass}>
        <h2 className={titleClass}>Контактные данные</h2>
        <div className="field-grid two">
          <div className="field">
            <label htmlFor="first_name">Имя *</label>
            <input
              id="first_name"
              required
              autoComplete="given-name"
              value={lead.first_name}
              onChange={(e) => update("first_name", e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="last_name">Фамилия *</label>
            <input
              id="last_name"
              required
              autoComplete="family-name"
              value={lead.last_name}
              onChange={(e) => update("last_name", e.target.value)}
            />
          </div>
        </div>
        <div className="field field--mt">
          <label htmlFor="patronymic">Отчество</label>
          <input
            id="patronymic"
            value={lead.patronymic}
            onChange={(e) => update("patronymic", e.target.value)}
          />
        </div>
      </section>

      <section className={cardClass}>
        <h2 className={titleClass}>О бизнесе</h2>
        <div className="field-grid two">
          <div className="field">
            <label htmlFor="business_niche">Ниша бизнеса</label>
            <input
              id="business_niche"
              value={lead.business_niche}
              onChange={(e) => update("business_niche", e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="company_size">Размер компании</label>
            <select
              id="company_size"
              value={lead.company_size}
              onChange={(e) => update("company_size", e.target.value)}
            >
              {selectOpts(opts.company_size_options)}
            </select>
          </div>
        </div>
        <div className="field-grid two field--mt">
          <div className="field">
            <label htmlFor="business_size">Размер бизнеса</label>
            <select
              id="business_size"
              value={lead.business_size}
              onChange={(e) => update("business_size", e.target.value)}
            >
              {selectOpts(opts.business_size_options)}
            </select>
          </div>
          <div className="field">
            <label htmlFor="business_info">Информация о бизнесе</label>
            <textarea
              id="business_info"
              rows={3}
              value={lead.business_info}
              onChange={(e) => update("business_info", e.target.value)}
            />
          </div>
        </div>
      </section>

      <section className={cardClass}>
        <h2 className={titleClass}>Задача и продукт</h2>
        <div className="field-grid two">
          <div className="field">
            <label htmlFor="task_volume">Объём задачи</label>
            <input
              id="task_volume"
              value={lead.task_volume}
              onChange={(e) => update("task_volume", e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="need_volume">Объём потребности</label>
            <select
              id="need_volume"
              value={lead.need_volume}
              onChange={(e) => update("need_volume", e.target.value)}
            >
              {selectOpts(opts.need_volume_options)}
            </select>
          </div>
        </div>
        <div className="field field--mt">
          <label htmlFor="task_type">Тип задачи</label>
          <input
            id="task_type"
            value={lead.task_type}
            onChange={(e) => update("task_type", e.target.value)}
          />
        </div>
        {variant === "admin" && (
          <div className="field field--mt">
            <label htmlFor="product_interest">Вид услуги *</label>
            <select
              id="product_interest"
              required
              value={lead.product_interest}
              onChange={(e) => update("product_interest", e.target.value)}
            >
              {selectOpts(opts.service_types)}
            </select>
          </div>
        )}
        <div className="field-grid two field--mt">
          <div className="field">
            <label htmlFor="deadline_result">Срок результата</label>
            <input
              id="deadline_result"
              placeholder="дата или период"
              value={lead.deadline_result}
              onChange={(e) => update("deadline_result", e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="role">Кто вы</label>
            <select id="role" value={lead.role} onChange={(e) => update("role", e.target.value)}>
              {ROLE_OPTIONS.map((o) => (
                <option key={o.value || "empty"} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          </div>
        </div>
      </section>

      <section className={cardClass}>
        <h2 className={titleClass}>Бюджет</h2>
        <div className="field">
          <label htmlFor="budget">Диапазон бюджета</label>
          <select id="budget" value={lead.budget} onChange={(e) => update("budget", e.target.value)}>
            {selectOpts(opts.budget_options)}
          </select>
        </div>
      </section>

      <section className={cardClass}>
        <h2 className={titleClass}>Связь</h2>
        <div className="field-grid two">
          <div className="field">
            <label htmlFor="preferred_contact_method">Предпочтительный способ связи</label>
            <select
              id="preferred_contact_method"
              value={lead.preferred_contact_method}
              onChange={(e) => update("preferred_contact_method", e.target.value)}
            >
              {CONTACT_METHODS.map((o) => (
                <option key={o.value || "empty-c"} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="convenient_time">Удобное время</label>
            <input
              id="convenient_time"
              placeholder="например: будни 12–18 МСК"
              value={lead.convenient_time}
              onChange={(e) => update("convenient_time", e.target.value)}
            />
          </div>
        </div>
        <div className="field field--mt">
          <label htmlFor="comments">Комментарии</label>
          <textarea
            id="comments"
            rows={4}
            value={lead.comments}
            onChange={(e) => update("comments", e.target.value)}
          />
        </div>
      </section>

      <button type="submit" className="submit-btn" disabled={status === "loading"}>
        {status === "loading" ? "Отправка…" : "Отправить заявку"}
      </button>

      {status === "success" && (
        <div className="message message--ok" role="status">
          {message}
        </div>
      )}
      {status === "error" && (
        <div className="message message--err" role="alert">
          {message}
        </div>
      )}
    </form>
  );
}
