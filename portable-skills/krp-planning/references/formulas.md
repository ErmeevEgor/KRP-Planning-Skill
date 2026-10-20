# Формулы КРП

Ниже `;` — разделитель аргументов для русской локали Google Sheets. В XLSX внутреннее представление формул может использовать запятые — ориентируйся на инструмент записи файла и обязательно проверяй результат после экспорта.

## Параметры

Пусть:

- `Rate` — ставка;
- `ProjectStart` — дата старта;
- `StreamFTE` — доступный FTE ресурса/команды;
- `TaskParallelFTE` — максимальный FTE, который реально можно применить к одной задаче;
- `Holidays` — диапазон нерабочих дат.

## Эффективный FTE задачи

Для обычной неделимой задачи безопасный default:

```text
EffectiveTaskFTE = MIN(StreamFTE; 1)
```

Если подтверждено, что задачу можно распараллелить:

```text
EffectiveTaskFTE = MIN(StreamFTE; TaskParallelFTE)
```

При `StreamFTE <= 1` отдельный `TaskParallelFTE` обычно не нужен.

### Ёмкость дня задачи

```gs
=8*EffectiveTaskFTE
```

## Стоимость задачи

```gs
=Hours*Rate
```

Пример:

```gs
=F4*$G$1
```

## Длительность задачи

```gs
=IF(Hours<=0;0;ROUNDUP(Hours/(8*EffectiveTaskFTE);0))
```

Не используй `StreamFTE > 1` как автоматический ускоритель одной задачи без подтверждения её распараллеливаемости.

## Календарные функции: стандартная пятидневка

Для обычного графика Пн–Пт **предпочитай** базовые функции:

- `WORKDAY` — следующий/конечный рабочий день;
- `NETWORKDAYS` — число рабочих дней между датами.

Это основной переносимый вариант для Excel / Google Sheets.

### Первая задача последовательной цепочки

Если `ProjectStart` может попасть на выходной/праздник:

```gs
=IF(Hours<=0;"";WORKDAY(ProjectStart-1;1;Holidays))
```

### Следующая задача последовательной цепочки

Надёжный паттерн при наличии нулевых строк:

```gs
=IF(Hours<=0;"";IF(MAX(previous_finish_range)=0;WORKDAY(ProjectStart-1;1;Holidays);WORKDAY(MAX(previous_finish_range);1;Holidays)))
```

`MAX(previous_finish_range)` позволяет пропустить строки без даты окончания.

### Дата окончания включительно

```gs
=IF(OR(Start="";Duration=0);"";WORKDAY(Start-1;Duration;Holidays))
```

Почему `Start-1`: задача длительностью 1 рабочий день должна закончиться в дату начала.

### Итоги потока

```gs
Hours = SUM(task_hours)
Cost = SUM(task_cost)
Start = MIN(active_task_starts)
Finish = MAX(active_task_finishes)
```

Универсальная длительность интервала:

```gs
=NETWORKDAYS(StreamStart;StreamFinish;Holidays)
```

### Итоги проекта с параллельными потоками

```gs
OverallStart = MIN(stream_starts)
OverallFinish = MAX(stream_finishes)
OverallDuration = NETWORKDAYS(OverallStart;OverallFinish;Holidays)
```

Не использовать `SUM(stream durations)` для параллельных потоков.

`MAX(stream durations)` допустим только как упрощение, если все потоки стартуют в одну дату и используют один календарь. Для переносимого КРП предпочтителен `NETWORKDAYS` по общему интервалу.

## Нестандартная рабочая неделя

Только если график **не** стандартный Пн–Пт, используй:

```gs
WORKDAY.INTL(...; WeekendMask; Holidays)
NETWORKDAYS.INTL(...; WeekendMask; Holidays)
```

`WeekendMask` должен быть явным параметром/документированным значением.

### XLSX compatibility gate

Перед выдачей Excel-файла проверь формулы на `_xlfn.`.

Недопустимо оставлять, например:

```text
_xlfn.WORKDAY.INTL(...)
_xlfn.NETWORKDAYS.INTL(...)
```

Если такое появилось после генерации/экспорта, замени на совместимые `WORKDAY` / `NETWORKDAYS` для стандартной пятидневки либо используй другой способ записи `*.INTL` и повторно проверь файл.

## Переменный объём

С checkbox:

```gs
=IF(Include;Quantity*HoursPerUnit;0)
```

Без checkbox:

```gs
=Quantity*HoursPerUnit
```

Стоимость:

```gs
=TotalHours*Rate
```

## Динамический текст результата

```gs
="Настроено "&Quantity&" видов документов и связанные маршруты"
```

Использовать только если число действительно является параметром.

## Проверка стоимости

При единой ставке:

```text
SUM(task_cost) == SUM(task_hours) × Rate
```

Если не совпадает — либо есть несколько ставок/корректировок, либо формульная ошибка.
