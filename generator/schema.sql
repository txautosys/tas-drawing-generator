-- The part library and the panel record. Each row keeps the workbook row it came from whole, in data
-- (text and numbers by header), so the generator reads the same rows from either; the named columns are
-- taken from data, for searching. library_columns keeps each tab's headers in order.

create table if not exists library_columns (
    tab      text not null,            -- Parts, Picks, Stock, Terminals, Panels
    position int  not null,
    name     text not null,
    primary key (tab, position)
);

create table if not exists parts (
    catalog     text primary key,
    position    int   not null,        -- its row in the workbook it was loaded from: the order of the library
    data        jsonb not null,
    mfg         text generated always as (data ->> 'Mfg') stored,
    kind        text generated always as (data ->> 'Kind') stored,
    description text generated always as (data ->> 'Description') stored,
    updated_at  timestamptz not null default now()
);

create table if not exists picks (
    id       bigserial primary key,
    position int   not null,           -- the first pick for a need is the one used
    data     jsonb not null,
    need     text generated always as (data ->> 'Need') stored,
    catalog  text generated always as (data ->> 'Catalog') stored
);

create table if not exists stock (
    id        bigserial primary key,
    position  int   not null,          -- most used first
    data      jsonb not null,
    enclosure text generated always as (data ->> 'Enclosure') stored,
    backplane text generated always as (data ->> 'Backplane') stored
);

create table if not exists terminals (
    id       bigserial primary key,
    position int   not null,
    data     jsonb not null,
    catalog  text generated always as (data ->> 'Catalog') stored,
    kind     text generated always as (data ->> 'Kind') stored
);

-- The tables the design rules size from (generator/design.py): code tables and rules, and parts picked by current.
create table if not exists sizing (
    id       bigserial primary key,
    position int   not null,
    data     jsonb not null
);

create table if not exists ranges (
    id       bigserial primary key,
    position int   not null,
    data     jsonb not null,
    catalog  text generated always as (data ->> 'Catalog') stored
);

-- Circuit templates (generator/circuits.py): what a circuit of a kind is made of.
create table if not exists templates (
    id       bigserial primary key,
    position int   not null,
    data     jsonb not null
);

create table if not exists template_parts (
    id       bigserial primary key,
    position int   not null,
    data     jsonb not null
);

create table if not exists panels (
    job      text  not null,
    panel    text  not null,
    position int   not null,           -- a rebuilt panel goes to the end, as in the workbook
    data     jsonb not null,
    primary key (job, panel)
);

-- What a part costs, from whom, when: typed by hand now, filled by vendor pricing and NetSuite later.
create table if not exists prices (
    id         bigserial primary key,
    catalog    text not null references parts (catalog) on update cascade on delete cascade,
    vendor     text not null,
    price      numeric(12, 2) not null,
    currency   text not null default 'USD',
    quoted_on  date,
    source     text,                   -- hand, vendor portal, email, NetSuite ...
    note       text,
    created_at timestamptz not null default now()
);
create index if not exists prices_catalog on prices (catalog, quoted_on desc);
