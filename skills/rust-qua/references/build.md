# Как писать новый Rust-код

Практическое руководство для случая, когда скилл подключён через `@rust-qua`: приложение или фича пишутся на Rust по правилам скилла. Если исходник уже есть на другом языке и его просят переписать на Rust — сначала открой `references/rewrite.md`. Сначала прочитай `Cargo.toml` и структуру проекта, потом следуй этому файлу.

## 1. Каркас проекта

- Новый проект: `cargo new --bin <name>` (или `cargo new --lib <name>` для библиотеки). Проверь edition в `Cargo.toml` — по умолчанию актуальный (2024 для свежих тулчейнов; если в проекте 2021 — не меняй без причины).
- Бинарник с нетривиальной логикой: `main.rs` — только разбор аргументов, инициализация логов и вызов `run() -> anyhow::Result<()>`; вся логика — в `lib.rs` и модулях, чтобы её можно было тестировать в `tests/`.
- Модули по фичам, а не по типам: `config.rs`, `db.rs`, `api/mod.rs`, `api/users.rs`, `parser.rs`. Публичным (`pub`) делай только то, что нужно снаружи модуля.
- Воркспейс — когда крейтов действительно несколько (библиотека + CLI, сервер + общие типы); не создавай воркспейс ради одного крейта.
- `Cargo.toml`: `rust-version` (MSRV), если проект распространяется; `[lints]` для правил, если они нужны всей команде; `[profile.release]` — по необходимости (см. `perf.md`).

## 2. Выбор зависимостей

Бери самые скучные и распространённые крейты; одну задачу — одна библиотека.

| Задача | Крейт | Заметки |
|---|---|---|
| async-рантайм | `tokio` (`rt-multi-thread`, `macros`, `net`, `fs`, `time`, `signal`) | не тащи для простого синхронного CLI |
| HTTP-сервер | `axum` + `tokio` + `tower-http` | `tracing` для логов, `serde` для JSON |
| HTTP-клиент | `reqwest` (`rustls-tls`, `json`) | один `Client` на приложение, таймауты обязательны |
| CLI | `clap` (derive) | `env`-фича для переменных окружения |
| Конфиг | `serde` + `toml` / `serde_json` / `serde_yaml` | + `config` или ручное слияние файла и env |
| Ошибки | `thiserror` (библиотеки), `anyhow` (приложения) | не смешивай в публичном API библиотеки |
| Логи | `tracing` + `tracing-subscriber` (`env-filter`) | вместо `println!` в сервисах; `RUST_LOG` |
| SQLite | `rusqlite` (`bundled`) или `sqlx` (`sqlite`, runtime-tokio) | `rusqlite` синхронный: в async — `spawn_blocking` |
| Postgres | `sqlx` (compile-time проверка запросов) или `tokio-postgres` | миграции — `sqlx::migrate!` / `refinery` |
| Регулярки | `regex` | компилируй один раз (`LazyLock` или поле структуры) |
| Время/даты | `chrono` или `time` | для интервалов — `std::time::Instant` |
| Случайность | `rand` | для токенов/паролей — `rand::rngs::OsRng` / `getrandom`, не «математический» ГПСЧ |
| Хеши/пароли | `argon2` / `bcrypt` для паролей; `sha2`, `hmac`, `hkdf` — по назначению | не храни пароли в открытом виде и не логируй секреты |
| Сериализация | `serde` + `serde_json` | derive-макросы включай точечно |
| Тесты | встроенный `#[test]`, `tempfile`, `proptest`, `insta`, `wiremock` | dev-dependencies |
| Параллелизм CPU | `rayon` | только для реально тяжёлых вычислений |

Правила: не подключай крейт с 100 зависимостей ради одной функции; проверяй, что крейт поддерживается; отключай `default-features`, если тянут лишнее (TLS, OpenSSL); фиксируй `Cargo.lock` в git для бинарников.

## 3. Ошибки

```rust
// Библиотека / модуль с публичным API
use thiserror::Error;

#[derive(Debug, Error)]
pub enum ConfigError {
    #[error("не удалось прочитать {path}")]
    Io { path: String, #[source] source: std::io::Error },
    #[error("некорректный TOML в {path}")]
    Parse { path: String, #[source] source: toml::de::Error },
    #[error("порт {0} вне диапазона 1..=65535")]
    BadPort(u16),
}

// Приложение: контекст на границах
use anyhow::Context;

fn load_config(path: &Path) -> anyhow::Result<Config> {
    let raw = std::fs::read_to_string(path)
        .with_context(|| format!("чтение конфига {}", path.display()))?;
    toml::from_str(&raw).with_context(|| format!("разбор конфига {}", path.display()))
}
```

- Никогда не `unwrap()` на пользовательском вводе, файлах, сети, БД, переменных окружения. В тестах `unwrap()`/`expect()` допустимы.
- `expect("...")` — только для доказанного инварианта, с причиной в сообщении (`expect("статический regex валиден")`).
- В HTTP-обработчиках не отдавай `Debug`-ошибки клиенту: логируй подробности, отвечай кодом 4xx/5xx и общим сообщением.
- Валидируй вход на границе (длина, диапазоны, формат) и дальше работай с типами, которые уже гарантируют корректность.

## 4. Конфигурация и CLI

```rust
use clap::Parser;
use serde::Deserialize;

#[derive(Parser, Debug)]
#[command(version, about)]
struct Cli {
    /// Путь к конфигу
    #[arg(short, long, env = "APP_CONFIG", default_value = "config.toml")]
    config: std::path::PathBuf,
    /// Уровень логов
    #[arg(long, env = "RUST_LOG", default_value = "info")]
    log: String,
}

#[derive(Deserialize, Debug, Clone)]
#[serde(deny_unknown_fields)]
struct Config {
    #[serde(default = "default_port")]
    port: u16,
}

fn default_port() -> u16 { 8080 }
```

- Дефолты — явными функциями; `deny_unknown_fields` помогает ловить опечатки в конфиге.
- Пароль/токены не печатай в логах и в `Debug` (используй newtype с ручным `Debug`).
- Пути — `PathBuf`/`Path`, не `String`.
- CLI-вывод в `stdout`, ошибки — в `stderr` и ненулевой код возврата (`std::process::exit(1)` после сообщения).

## 5. HTTP-сервис (axum + tokio)

```rust
use axum::{extract::State, http::StatusCode, response::IntoResponse, routing::get, Json, Router};
use std::sync::Arc;

#[derive(Clone)]
struct AppState {
    // pool: SqlitePool, reqwest: reqwest::Client, config: Arc<Config>
}

async fn health() -> &'static str { "ok" }

async fn create_item(
    State(state): State<Arc<AppState>>,
    Json(payload): Json<CreateItem>,
) -> Result<(StatusCode, Json<Item>), AppError> {
    let item = state.items.create(payload).await?; // ошибки — через AppError -> IntoResponse
    Ok((StatusCode::CREATED, Json(item)))
}

pub fn app(state: Arc<AppState>) -> Router {
    Router::new()
        .route("/health", get(health))
        .with_state(state)
        // .layer(TraceLayer::new_for_http())
        // .layer(TimeoutLayer::new(Duration::from_secs(30)))
}
```

- `main`: инициализировать `tracing_subscriber`, загрузить конфиг, поднять БД/миграции, собрать `Router`, слушать `TcpListener`, корректно завершаться по `tokio::signal::ctrl_c()` / SIGTERM (`with_graceful_shutdown`).
- Один `reqwest::Client` в состоянии (пул соединений), таймауты заданы явно.
- Блокирующая работа (файлы, `rusqlite`, хеширование паролей) — `tokio::task::spawn_blocking`, не в async-обработчике напрямую.
- Лимиты на размер тела запроса и время выполнения; `tower_http::limit::RequestBodyLimitLayer`, `tower_http::timeout::TimeoutLayer`.
- `AppError` реализует `IntoResponse`: маппинг вариантов на 400/401/403/404/409/500, логирование 5xx.

## 6. База данных

- `rusqlite`: `Connection` не `Sync`, для сервера — пул (`r2d2_sqlite` или `tokio_rusqlite`) либо `spawn_blocking` с отдельным соединением; на каждый запрос не открывай БД заново.
- `sqlx`: пул `SqlitePool`/`PgPool`, `sqlx::migrate!("./migrations")` при старте, запросы только с параметрами (`sqlx::query!` / `query(...).bind(...)`).
- Никогда не собирай SQL через `format!` с пользовательскими данными — только параметры `?` / `$1`.
- Пачка вставок — в транзакции (`tx = conn.transaction()?; ... tx.commit()?`).
- Индексы под реальные запросы; проверяй план `EXPLAIN QUERY PLAN`.
- Временные метки — в UTC; для интерфейса конвертируй на границе.

## 7. Конкурентность

- Обмен между задачами — каналы (`tokio::sync::mpsc` для потока сообщений, `oneshot` для ответа, `broadcast` для событий).
- Общее изменяемое состояние — `Arc<Mutex<T>>` только когда действительно нужно; для чтения с редкой записью — `RwLock`; счётчики — атомики.
- Не держи guard через `.await` (для `tokio::sync::Mutex` это разрешено, но всё равно сужай область).
- Ограничивай параллелизм (`Semaphore`, `buffer_unordered(n)`), не запускай неограниченное число задач.
- Потоки ОС — только для CPU-bound работы без async; иначе `rayon` или `spawn_blocking`.

## 8. Безопасность по умолчанию

- Секреты — из env/конфига, не из кода и не из логов; `.env` и ключи — в `.gitignore`.
- Файлы по пользовательскому пути: проверяй, что итоговый путь остаётся внутри разрешённой директории (`canonicalize` + `starts_with`).
- Внешние команды — только `std::process::Command` с массивом аргументов, без `sh -c`/`cmd /C` со склейкой строк.
- TLS-сертификаты не отключай (`danger_accept_invalid_certs` — нет).
- Не используй `unsafe` без необходимости и без `// SAFETY:`.

## 9. Тесты для нового кода

- Минимум: успешный путь + ошибка/граница на каждую функцию с логикой; для HTTP-обработчика — тест через `tower::ServiceExt::oneshot` без реального порта; для БД — временный файл или `:memory:`.
- Тесты пиши рядом с кодом (`#[cfg(test)] mod tests`) или в `tests/` для публичного API — см. `tests.md`.
- Новая функция без тестов считается незаконченной, если только пользователь явно не попросил «без тестов».

## 10. Чеклист перед сдачей

1. `cargo fmt` — код отформатирован.
2. `cargo clippy --all-targets --all-features -- -D warnings` — чисто (или `python scripts/rust_check.py`).
3. `cargo test` — зелёный, включая новые тесты.
4. `cargo build --release` — если это бинарник/сервис, проверь, что релизная сборка собирается.
5. Прочитай `git diff` целиком: нет отладочных `dbg!`/`println!`, закомментированного кода, `todo!()`, случайных файлов.
6. В финальном ответе: что сделано, какие команды реально запущены и с каким результатом, что осталось/не проверено.
