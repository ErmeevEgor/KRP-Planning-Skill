# Changelog

## 2.4.0

Смета объединяет сроки и коммерческое предложение, архитекторы расположены до границ цен. Параметры и расшифровка задач объединены в мастере. Удалены дублирующие вкладки.

## 2.3.1

Динамическое округление коммерческих цен этапов до общей ставки. Фиксированная цена вверх, минимум вниз и максимум вверх. Итоги из округлённых этапов.

## 2.3.0

Единый лист по этапам, прямой ввод в реестрах, функциональный и технический архитекторы, единая вилка каждого варианта. Убраны окно и зависимость от шаблона 2.2.

## 2.2.0

Мастер с черновиками, применением и независимым просмотром. Добавлена форма Apps Script для копируемого шаблона.

## 2.1.0

Разделены опытная эксплуатация и внедрение. Добавлены нормативы, интеграции, миграция, роли, управление и границы цены.

## 2.0.0

Добавлены выбор этапов по материалам встреч, каталог задач, варианты, реестры, контроль оплаты, сохранение ручных правок и тесты расчётов.

## 0.1.1 — bugfix

- Standard 5/2 calendar now defaults to `WORKDAY` / `NETWORKDAYS`.
- `WORKDAY.INTL` / `NETWORKDAYS.INTL` reserved for non-standard weekend masks.
- Added XLSX compatibility gate: `_xlfn.*` calendar formulas are an error.
- `Поток` and `Предшественник` are conditional columns; omit them in simple sequential plans.
- If these columns are present, they must participate in formulas/grouping.
- Added task-level FTE parallelism guard: `StreamFTE > 1` does not automatically compress an indivisible task.
- Added tests for team FTE and confirmed task parallelism.
