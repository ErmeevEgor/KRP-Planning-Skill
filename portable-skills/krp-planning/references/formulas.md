# Формулы КРП

Ниже `;` — разделитель аргументов для русской локали Google Sheets. В локали с запятыми замените его на `,`.

## Параметры

Пусть:

- `Rate` — ставка;
- `ProjectStart` — дата старта;
- `FTE` — средний FTE;
- `Holidays` — диапазон нерабочих дат.

### Ёмкость дня

```gs
=8*FTE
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
=IF(Hours<=0;0;ROUNDUP(Hours/(8*FTE);0))
```

Пример:

```gs
=IF(F4<=0;0;ROUNDUP(F4/(8*$L$1);0))
```

## Первая задача последовательного потока

```gs
=IF(Hours<=0;"";ProjectStart)
```

## Следующая задача последовательного потока

Надёжный паттерн при наличии нулевых строк:

```gs
=IF(Hours<=0;"";IF(MAX(previous_finish_range)=0;ProjectStart;WORKDAY.INTL(MAX(previous_finish_range);1;1;Holidays)))
```

`MAX(previous_finish_range)` позволяет пропустить строки без даты окончания.

## Дата окончания включительно

```gs
=IF(OR(Start="";Duration=0);"";WORKDAY.INTL(Start-1;Duration;1;Holidays))
```

Почему `Start-1`: задача длительностью 1 рабочий день должна закончиться в дату начала.

## Итоги потока

```gs
Hours = SUM(task_hours)
Cost = SUM(task_cost)
Start = MIN(active_task_starts)
Finish = MAX(active_task_finishes)
```

Если поток строго последовательный, его длительность может быть суммой длительностей задач. Универсальнее:

```gs
=NETWORKDAYS.INTL(StreamStart;StreamFinish;1;Holidays)
```

## Итоги проекта с параллельными потоками

```gs
OverallStart = MIN(stream_starts)
OverallFinish = MAX(stream_finishes)
OverallDuration = NETWORKDAYS.INTL(OverallStart;OverallFinish;1;Holidays)
```

Не использовать `SUM(stream durations)` для параллельных потоков.

`MAX(stream durations)` допустим только как упрощение, если все потоки стартуют в одну дату и используют один календарь. Для переносимого КРП предпочтителен `NETWORKDAYS.INTL` по общему интервалу.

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
