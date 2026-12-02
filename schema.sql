-- DATALAJU SQL Analytics Project
-- PostgreSQL 16

CREATE TABLE companies (
    company_id         text PRIMARY KEY,
    name               text NOT NULL,
    industry           text NOT NULL,
    company_size       text NOT NULL,
    country            text NOT NULL,
    city               text NOT NULL,
    acquisition_source text NOT NULL,
    mrr_idr            integer NOT NULL,
    plan_type          text NOT NULL,
    signup_date        date NOT NULL
);

CREATE TABLE users (
    user_id         text PRIMARY KEY,
    company_id      text REFERENCES companies(company_id),
    role            text NOT NULL,
    signup_date     date NOT NULL,
    last_login_date date NOT NULL,
    status          text NOT NULL,
    is_admin        boolean NOT NULL
);

CREATE TABLE subscriptions (
    sub_id       text PRIMARY KEY,
    company_id   text NOT NULL REFERENCES companies(company_id),
    plan_type    text NOT NULL,
    start_date   date NOT NULL,
    end_date     date,
    mrr_idr      integer NOT NULL,
    status       text NOT NULL,
    trial_start  date NOT NULL,
    trial_end    date NOT NULL,
    churn_reason text
);

CREATE TABLE payments (
    payment_id     text PRIMARY KEY,
    sub_id         text NOT NULL REFERENCES subscriptions(sub_id),
    company_id     text NOT NULL REFERENCES companies(company_id),
    amount_idr     integer NOT NULL,
    payment_date   date NOT NULL,
    status         text NOT NULL,
    payment_method text NOT NULL,
    invoice_number text NOT NULL
);

CREATE TABLE events (
    event_id   text PRIMARY KEY,
    user_id    text NOT NULL REFERENCES users(user_id),
    company_id text REFERENCES companies(company_id),
    event_type text NOT NULL,
    event_date date NOT NULL,
    event_time time NOT NULL,
    session_id text NOT NULL
);

CREATE INDEX users_company_idx ON users(company_id);
CREATE INDEX subscriptions_company_idx ON subscriptions(company_id);
CREATE INDEX payments_sub_idx ON payments(sub_id);
CREATE INDEX payments_company_idx ON payments(company_id);
CREATE INDEX events_user_idx ON events(user_id);
CREATE INDEX events_company_date_idx ON events(company_id,event_date);
