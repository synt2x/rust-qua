# rust-quality

Скилл для агентов (OpenCode / Claude Code) по работе с Rust-кодом: разработка на Rust по правилам скилла (подключается через `@rust-quality`), ревью того, что написал пользователь, тесты, clippy/rustfmt и производительность.

Когда пользователь пишет промпт и подключает `@rust-quality`, приложение/фича пишется на Rust и следует правилам скилла: идиоматичный код, типизированные ошибки, тесты, чистые `fmt`/`clippy`, разумная производительность.

## Что внутри

```
rust-quality/
├── SKILL.md                  # маршрутизация, @rust-quality, ключевые принципы
├── references/
│   ├── build.md              # как писать новый Rust-код: структура, крейты, шаблоны
│   ├── review.md             # чеклист ревью, Rust-ловушки, разбор ошибок компилятора
│   ├── tests.md              # unit/integration/doc-тесты, async, property/snapshot, изоляция
│   ├── clippy.md             # флаги, частые линты и осмысленные фиксы
│   └── perf.md               # измерение, профилирование, каталог оптимизаций
└── scripts/
    └── rust_check.py         # fmt + clippy + test одним прогоном, компактная сводка
```

`SKILL.md` намеренно короткий: подробности лежат в `references/` и читаются только по нужной теме.

## Установка

Скопировать эту папку в каталог скиллов нужного агента:

| Агент | Каталог |
|---|---|
| OpenCode | `~/.agents/skills/` (или `~/.config/opencode/skills/`) |
| Claude Code | `~/.claude/skills/` |

Windows (PowerShell):

```powershell
$src = (Resolve-Path .\rust-quality).Path
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.agents\skills\rust-quality"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.config\opencode\skills\rust-quality"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.claude\skills\rust-quality"
```

## Скрипт проверки

```bash
python scripts/rust_check.py                      # fmt --check, clippy -D warnings, cargo test
python scripts/rust_check.py -p my-crate          # только один крейт воркспейса
python scripts/rust_check.py --default-features   # без --all-features
python scripts/rust_check.py --fix                # сначала применить fmt и clippy --fix
python scripts/rust_check.py --manifest-path path/to/Cargo.toml -v
```

Нужны Python 3.9+ и `cargo` в `PATH`. Код возврата 0 — все шаги прошли, 1 — что-то упало, 2 — ошибка запуска.

## Статус

Черновик: содержимое не проходило прогон через eval-цикл `skill-creator` (сравнение с/без скилла на тестовых промптах).
