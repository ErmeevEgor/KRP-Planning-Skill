# Публикация KRPPlanningSkill в GitHub

Пакет уже подготовлен как локальный git-репозиторий. Осталось создать пустой репозиторий в GitHub и отправить туда локальную историю.

## Вариант 1 — через сайт GitHub

1. Откройте GitHub → **New repository**.
2. Имя: `KRPPlanningSkill`.
3. Выберите `Private` или `Public`.
4. **Не** создавайте README, `.gitignore` и License — они уже есть локально.
5. Создайте репозиторий.
6. Скопируйте HTTPS URL репозитория.

В распакованной папке `KRPPlanningSkill` выполните:

```powershell
git remote add origin https://github.com/<ВАШ_LOGIN>/KRPPlanningSkill.git
git branch -M main
git push -u origin main
```

Если `origin` уже существует:

```powershell
git remote -v
git remote set-url origin https://github.com/<ВАШ_LOGIN>/KRPPlanningSkill.git
git push -u origin main
```

## Вариант 2 — GitHub CLI

Если установлен `gh` и выполнен `gh auth login`:

```powershell
gh repo create KRPPlanningSkill --private --source=. --remote=origin --push
```

Для публичного репозитория замените `--private` на `--public`.

## Проверка после публикации

В GitHub должны быть доступны:

```text
README.md
PUBLISHING.md
portable-skills/krp-planning/SKILL.md
portable-skills/krp-planning/PROMPT.md
portable-skills/krp-planning/references/
portable-skills/krp-planning/examples/
tests/
```

## Как использовать после публикации

В новом чате приложите исходный КРП / файл оценки / перечень задач и напишите:

```text
Используй актуальный skill krp-planning из репозитория:
https://github.com/<ВАШ_LOGIN>/KRPPlanningSkill

Сформируй КРП с графиком по приложенным материалам.
Ставку, дату старта, FTE и переменный объём вынеси в параметры.
Стоимость, длительность и даты свяжи формулами.
Учитывай рабочий календарь, зависимости и параллельные потоки.
Не придумывай отсутствующие оценки и зависимости.
```

Основной файл:

```text
portable-skills/krp-planning/SKILL.md
```

## Обновление версии

После изменения логики:

```powershell
git status
git add .
git commit -m "Update KRP planning skill"
git push
```

При существенном изменении обновите `portable-skills/krp-planning/release.json`.

Запуск тестов:

```powershell
python -m unittest discover -s tests -v
```
