<div align="center">
  <img src="assets/banner.png" alt="rust-qua — оранжево-зелёный баннер" width="100%" />
</div>

<p align="center">
  <a href="README.md">English</a> · <strong>Русский</strong>
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=19&pause=1400&color=3DDC84&center=true&vCenter=true&width=820&lines=%D0%9D%D0%B0%D0%BF%D0%B8%D1%88%D0%B8+%40rust-qua+%D0%B2+%D0%BF%D1%80%D0%BE%D0%BC%D0%BF%D1%82%D0%B5+%E2%80%94+%D0%BF%D0%BE%D0%BB%D1%83%D1%87%D0%B8+%D0%BA%D0%BE%D0%B4+%D0%BD%D0%B0+Rust.;%D0%A0%D0%B5%D0%B2%D1%8C%D1%8E.+%D0%A2%D0%B5%D1%81%D1%82%D1%8B.+%D0%A7%D0%B8%D1%81%D1%82%D1%8B%D0%B9+clippy.;%D0%A1%D0%BD%D0%B0%D1%87%D0%B0%D0%BB%D0%B0+%D0%B7%D0%B0%D0%BC%D0%B5%D1%80+%E2%80%94+%D0%BF%D0%BE%D1%82%D0%BE%D0%BC+%D1%83%D1%81%D0%BA%D0%BE%D1%80%D0%B5%D0%BD%D0%B8%D0%B5." alt="Typing SVG" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Rust-1D211B?style=for-the-badge&logo=rust&logoColor=FF9D65" alt="Rust" />
  <img src="https://img.shields.io/badge/agents-OpenCode%20%7C%20Claude%20Code-1D211B?style=for-the-badge&logo=claude&logoColor=3DDC84" alt="OpenCode и Claude Code" />
  <img src="https://img.shields.io/badge/license-MIT-1D211B?style=for-the-badge&logo=opensourceinitiative&logoColor=3DDC84" alt="MIT" />
</p>

## { Что это }

**rust-qua** — скилл для агентов-разработчиков, который держит любую задачу на Rust на одной планке: идиоматичный код, типизированные ошибки, реальные тесты, ноль предупреждений clippy и измеренная производительность.

Упомяни `@rust-qua` в промпте — и результат будет **только на Rust**, с чего бы ты ни начинал:

| Что на входе | Что получится |
| :--- | :--- |
| **Только идея** — `@rust-qua сделай CLI для заметок с SQLite` | Новый Cargo-проект с нуля: типизированные ошибки, тесты, чистый `fmt`/`clippy`, отчёт о реально запущенных командах. |
| **Приложение на Python / JS / Go / C# / Java…** — `@rust-qua перепиши этот проект на Rust` | Полный порт на Rust: поведение, CLI/API и форматы данных сохранены, parity-тесты против оригинала; внутри не осталось Python/Node-обёртки. |
| **Уже Rust-код** — `@rust-qua посмотри, что я написал` | Ревью, тесты, clippy/rustfmt или производительность по тем же правилам. |

Работает и без упоминания: любой Rust-код, `Cargo.toml`, предупреждение clippy, падающий тест или вопрос про производительность запускают скилл.

## { Что внутри }

| Файл | Роль |
| :--- | :--- |
| [`skills/rust-qua/SKILL.md`](skills/rust-qua/SKILL.md) | Маршрутизация, режим `@rust-qua`, ключевые правила |
| [`references/build.md`](skills/rust-qua/references/build.md) | Новый код на Rust: структура, крейты, шаблоны CLI / HTTP / БД / конфига, чеклист |
| [`references/rewrite.md`](skills/rust-qua/references/rewrite.md) | Переписывание приложения с Python / JS / Go / C# / Java на Rust: инвентаризация, эталон поведения, таблица крейтов, parity-тесты |
| [`references/review.md`](skills/rust-qua/references/review.md) | Чеклист ревью, Rust-ловушки, ошибки компилятора, шаблон отчёта |
| [`references/tests.md`](skills/rust-qua/references/tests.md) | Unit / integration / async / property / snapshot-тесты, изоляция |
| [`references/clippy.md`](skills/rust-qua/references/clippy.md) | Флаги, частые линты и осмысленные фиксы |
| [`references/perf.md`](skills/rust-qua/references/perf.md) | Измерение, профилирование, каталог оптимизаций |
| [`scripts/rust_check.py`](skills/rust-qua/scripts/rust_check.py) | `fmt` + `clippy` + `test` одним прогоном с компактной сводкой |

`SKILL.md` намеренно короткий: детали лежат в `references/` и подгружаются только под текущую задачу.

## { Как работает }

1. **`@rust-qua` = только Rust.** Результат пишется на Rust на базе Cargo и следует правилам скилла. Из идеи — новое Rust-приложение; из другого языка — порт на Rust с parity-тестами; никогда не обёртка вокруг старого кода и никогда не другой язык, потому что «так короче».
2. **Сначала факты.** Никаких «компилируется», «проходит» или «быстрее» без реально запущенной команды в этом проекте.
3. **Ревью «посмотри, что я написал».** Diff + окружающий код + реальные проверки; находки по severity `critical` / `major` / `minor` / `nit` с `path:line`, сценарием поломки и минимальным фиксом.
4. **Тесты.** Поведение и границы, а не реализация; баг начинается с падающего теста.
5. **Clippy и fmt.** `cargo clippy --all-targets --all-features -- -D warnings`; `#[allow(...)]` только точечно и с причиной.
6. **Производительность.** Релизная сборка, сначала бенчмарк или профилировщик, потом та же мерка после правки.

## { Установка }

### Skills CLI

Нужен только Node.js **22.20+**:

```bash
npx skills add synt2x/rust-qua -g -a opencode
```

Для Claude Code:

```bash
npx skills add synt2x/rust-qua -g -a claude-code
```

Сразу в оба:

```bash
npx skills add synt2x/rust-qua -g -a opencode claude-code
```

Без `-g` скилл ставится в текущий проект, а не глобально.

### Вручную

Скопируй [`skills/rust-qua`](skills/rust-qua) в каталог скиллов своего агента:

```powershell
$src = ".\skills\rust-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.agents\skills\rust-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.config\opencode\skills\rust-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.claude\skills\rust-qua"
```

| Агент | Каталог |
| :--- | :--- |
| OpenCode | `~/.agents/skills/` или `~/.config/opencode/skills/` |
| Claude Code | `~/.claude/skills/` |

### Плагин Claude Code

```bash
/plugin marketplace add synt2x/rust-qua
/plugin install rust-qua@rust-qua
```

## { Гейт качества }

```bash
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test

# всё сразу (нужны Python 3.9+ и cargo в PATH)
python skills/rust-qua/scripts/rust_check.py
python skills/rust-qua/scripts/rust_check.py -p my-crate --default-features
python skills/rust-qua/scripts/rust_check.py --fix
```

`rust_check.py` запускается из корня крейта или воркспейса, показывает полный вывод только упавших шагов и заканчивает прогон сводной таблицей.

## { Статус }

Черновик: правила, reference-файлы и скрипт готовы, скрипт проверен на успешном и провальном сценариях. Eval-цикл `skill-creator` (сравнение с/без скилла на тестовых промптах) ещё не запускался.

## { Лицензия }

MIT — см. [LICENSE](LICENSE).

---

<p align="center">
  <sub>{ Написано на Rust, проверено на Rust. Issues и идеи приветствуются. }</sub>
</p>
