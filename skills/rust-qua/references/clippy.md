# Clippy, rustfmt и предупреждения

## Базовые команды

```bash
cargo fmt --check                                  # форматирование (показать отличия)
cargo fmt                                          # отформатировать
cargo fmt --all -- --check                         # весь воркспейс

cargo clippy --all-targets --all-features -- -D warnings
cargo clippy -p my-crate --all-targets -- -D warnings
cargo clippy --workspace --all-targets -- -D warnings
cargo clippy --fix --allow-dirty --allow-staged --all-targets   # авто-фиксы, затем перечитать diff
cargo clippy -- -W clippy::pedantic                # разово посмотреть строгие замечания
```

- `--all-targets` включает тесты, примеры и бенчмарки — предупреждения в них тоже нужно чинить.
- `--all-features` может не собираться, если фичи взаимоисключающие: тогда перечисли реальные комбинации через `--features`.
- В воркспейсе указывай `-p`/`--workspace`, чтобы не ждать проверки всего дерева.
- `-D warnings` превращает предупреждения в ошибки — это то, что должно быть зелёным перед сдачей.

## Как относиться к замечаниям

1. **correctness / suspicious** — почти всегда настоящий баг. Сначала пойми, что именно не так, и только потом правь.
2. **style / complexity / perf** — смотри по ситуации. Иногда предложение ухудшает читаемость или ломает публичный API (например, `ptr_arg` на `&String` в публичной функции, которая уже выпущена).
3. **pedantic / restriction / nursery** — не включай глобально без договорённости с командой; разовые прогоны полезны как источник идей.
4. Если правило действительно не подходит — `#[allow(clippy::lint_name, reason = "почему так")]` на минимальной области (строка/функция/модуль). Комментарий обязателен: без него следующий читатель удалит `allow` или скопирует его как карго-культ.
5. Никогда не добавляй `#![allow(warnings)]`, `#![allow(clippy::all)]` или `-A warnings` в CI, чтобы «позеленело».

## Частые линты и осмысленные фиксы

| Линт | Что не так | Как чинить по-настоящему |
|---|---|---|
| `clone_on_copy` | `.clone()` у `Copy`-типа | убрать `.clone()` |
| `redundant_clone` | клон, который сразу отбрасывается | убрать или переставить владение |
| `needless_borrow` / `needless_borrows_for_generic_args` | лишний `&`/`&mut` | убрать |
| `ptr_arg` | `&String`, `&Vec<T>`, `&PathBuf` в параметрах | `&str`, `&[T]`, `&Path` (если API ещё не заморожен) |
| `needless_return` | `return x;` в конце функции | `x` |
| `single_match` / `if let` | `match` с одним полезным плечом | `if let` |
| `manual_unwrap_or` / `manual_unwrap_or_default` | `match` на `Option`/`Result` | `unwrap_or`, `unwrap_or_default`, `map_or` |
| `map_entry` | `if map.contains_key(&k) { .. } else { insert }` | `map.entry(k).or_insert(..)` / `and_modify` |
| `unwrap_or_default` на `or_insert` | `*map.entry(k).or_insert(String::new())` | `map.entry(k).or_default()` |
| `len_zero` | `v.len() == 0` | `v.is_empty()` |
| `useless_vec` | `vec![..]` там, где хватает массива/среза | `[..]` или `&[..]` |
| `redundant_field_names` | `Foo { x: x }` | `Foo { x }` |
| `needless_range_loop` | `for i in 0..v.len() { v[i] }` | `for x in &v` / `for (i, x) in v.iter().enumerate()` |
| `derivable_impls` | ручной `Default`/`From` из очевидного | `#[derive(Default)]` |
| `new_without_default` | публичный `new()` без `Default` | добавить `impl Default` (или `#[derive(Default)]`) |
| `result_large_err` | большой `Err`-вариант в каждом `Result` | `Box<LargeError>` или уменьшить ошибку |
| `large_enum_variant` | один вариант сильно больше других | `Box` для большого варианта |
| `too_many_arguments` | 8+ параметров | сгруппировать в структуру-параметры (иногда `allow` оправдан) |
| `type_complexity` | вложенный тип в сигнатуре | `type`-алиас или структура |
| `arc_with_non_send_sync` | `Arc<T>`, где `T` не `Send + Sync` | `Rc` или сделать `T` потокобезопасным |
| `await_holding_lock` | guard мьютекса живёт через `.await` | сузить область или `tokio::sync::Mutex` |
| `cast_possible_truncation` (pedantic) | `as u32` от `usize`/`i64` | `try_into()` с обработкой ошибки |
| `suspicious_arithmetic_impl` | `Add`/`Sub` делают не сложение | перечитать семантику оператора |
| `eq_op` | `x == x` | почти всегда баг или лишнее условие |

Полный список — в документации Clippy (`rustup component add clippy`, `cargo clippy --explain <lint>`).

## Настройка линтов в `Cargo.toml`

Вместо `#![allow(...)]` по файлам предпочитай таблицу `[lints]` (Rust 1.74+):

```toml
[lints.rust]
unsafe_op_in_unsafe_fn = "deny"
missing_docs = "warn"

[lints.clippy]
# базовые группы уже включены по умолчанию; pedantic — по желанию и с приоритетом
pedantic = { level = "warn", priority = -1 }
too_many_arguments = "allow"   # конкретное правило, а не вся группа
```

- `priority = -1` нужен, чтобы отдельные правила ниже могли переопределять группу `pedantic`.
- Для библиотек с MSRV: `[lints.clippy]` и `rust-version` в `Cargo.toml` — clippy не будет предлагать API новее MSRV.
- CI: `cargo fmt --check && cargo clippy --all-targets --all-features -- -D warnings && cargo test`.

## Предупреждения компилятора

- `unused_variables`, `dead_code`, `unused_imports` — чинить, а не замазывать `_`-префиксами, если переменная должна использоваться.
- `deprecated` — заменить на актуальный API; если нельзя, `#[allow(deprecated)]` с комментарием и сроком.
- `unexpected_cfgs` — объявить фичи в `Cargo.toml` (`[features]` / `[lints.rust] unexpected_cfgs = ...`), а не игнорировать.
