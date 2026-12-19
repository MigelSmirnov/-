# /task — продолжение работы над Vital Vibe

PresuPro 19.12.2026 — в пилоте проверены 6 пакетов. Сверить цены, дату, IVA и монтирования VPS до включения. См. sandbox/presupro-public/architecture/package-pilot.md.

Это вход для владельца и следующего разработчика. Папка видна в GitHub и связана с корневым README, но не включается в сайт. Это рабочие заметки, а не новое место хранения бизнес-контента и не замена архитектурным контрактам.

## С чего начать

1. Проверить `git status -sb` и актуальность `main`; для новых задач использовать отдельную ветку. `release/vps-migration` — историческая ветка подготовки переноса. Сохранить чужие незавершённые изменения; не применять и не удалять stash вслепую.
2. Прочитать [AGENTS.md](../AGENTS.md) и перечисленные там контракты в указанном порядке.
3. Первый visual baseline утверждён; accessibility/token layer и текущий bounded responsive-image scope зелёные. История image work — в [002 — responsive image optimization](002-responsive-images.md).
4. По завершении обновить этот список, [HANDOFF.md](../HANDOFF.md) и [session-state.yaml](../architecture/session-state.yaml); записать реальные проверки и ограничения.

## Редакционное правило владельца

Статьи сохраняют исходный авторский текст и логику. Не превращать их в сокращённые отчёты по фото. Восстановлены полный исходник о покраске и полная статья о стоимости ремонта с разделами про полы; фотографии иллюстрируют текст.

## Текущая точка

- PresuPro: серверная функция для фиксированных нетто-цен EUR и IVA 21% готова. 37 локальных тестов прошли. Операция подключена через HTTP и MCP, локально прошли 38 тестов. Проверка токенов и SQLite подключены к MCP; 40 тестов прошли локально. Создание и расчёт черновика проверены через MCP, 41 тест прошёл локально. Для внешнего клиента остаются провайдер входа и размещение.

- PresuPro: added read-only local discovery orchestrator (c3533ea) and six synthetic tests (8509014). Uses canonical module paths, existing AST visitor, uppercase constant declarations, spec slice and reconciliation; lists JS files for separate review. Reports private evidence to stdout only. CI and real private checkout execution pending; no inventory completion or migration approval. Next: verify CI, run on pinned private checkout with report outside public repo, review signatures and dependencies.

- PresuPro: reconciliation CI success (run 47393411473). Read-only preliminary top-level declaration comparison covered all 24 canonical module paths. This was a connector text scan, not execution of AST reconciliation; constants, nested callables, signatures, dependencies and non-spec files remain to be reviewed. Detailed findings remain private. Next: run actual AST reconciliation on a pinned private checkout with explicit owner mapping; complete full-tree inventory. No product or deployment changes.

- PresuPro: spec slice committed CI verified (run 47389361659, unittest step success). Added advisory owner-qualified spec/AST reconciliation (a75a6c9) and seven synthetic tests (1108f19), new CI pending verification. Explicit upstream owner mapping and private inventory still required; no signature/parity or migration gate passed. No product or deployment changes.

- PresuPro: added independent read-only Factory-style spec slice (4d603b0) and seven synthetic tests (15b8279). Local prototype passed seven tests; committed version and CI not yet verified. Module-level declared one-hop edges and textual model references are advisory, not complete dependency or callable evidence. Private inputs/outputs must stay outside public repository. Next: verify committed tests, reconcile spec with source inventory; no application or policy changes.

- PresuPro Discovery (2026-12-04): private source read access restored; owner-approved Architecture Control proposal reviewed. Prior discovery reports and current calculation/models/browser code inspected. Public-safe verification plan now contains P01–P14 (7bea618); backend/browser/export consistency and missing-price semantics require explicit verification. Owner-reported 54 Python/JS files; complete private callable inventory and pinned parity evidence still pending. No new tests executed, application source or deployment. Next: finish private callable inventory and review dispositions before typed public contracts.

- PresuPro: hardened AST indexer against missing internal import targets and duplicate module names (41c9475, 72dcd57). All 14 synthetic tests passed CI run 47121699853. Private upstream access not established in this session; callable inventory and runtime/product evidence remain pending. No deployment.

- PresuPro pilot: initial 8 synthetic tests passed CI run 47119794086. Added preliminary migration map (26 groups), rule mapping (18 rules), readiness checker, MCP name comparison, index freshness and four extended tests. Extended CI run 47121049245 passed all 12 synthetic tests. Runtime discovery, typed public contracts, private callable inventory and product evidence remain pending; readiness is advisory in pilot CI, not a release gate. No deployment.

- PresuPro pilot: initial structural checker, eight synthetic tests, repository-local engineering skills and branch-scoped CI committed. CI run 47119794086 started; result not yet verified. Public surface, migration dispositions, rule-test mapping, index freshness and private inventory remain pending. No application source or deployment.

- PresuPro Public pilot: architecture manifest and static AST index/graph generator committed in sandbox/presupro-public (cebb431, 18f4452). No application source yet; no generated graph or tests executed. Next: review manifest/scopes, implement checker and tests, run repository checks, complete private upstream inventory before migration. No deployment or main changes.

- Статья VVC-ART-004 «Как следить за ремонтом и понимать, на что уходят деньги» перенесена из черновика PR #10 в публичные таблицы на ES/EN/RU (английский перевод новый). Скриншот поста из Facebook заменён прямым снимком демо-кабинета; на фото чеков размыт штамп поставщика. Проверки прошли, на VPS не выкладывалось. См. [запись](../architecture/project-tracking-publication-20261028.md).

- По подтверждению владельца production работает на VPS. Последний релиз, **зафиксированный в документации**, — `20261019-a1e18f7`; актуальный symlink на сервере в этой документационной ревизии не проверялся. Историческая инструкция переноса — [003](003-vps-cutover.md), не текущий план запуска.

- Текущий `main` и публичная запись агента VVC в 1F916 опубликованы на VPS как
  `20261019-a1e18f7`. ES/EN/RU-футеры локализованы; `rel="me"`, Organization
  `sameAs` и `llms.txt` ведут на один профиль. Bundle CI, Visual QA и 43
  публичных маршрута прошли. Откат: `20261010-7fbbe65`.

- [Общий релиз Facebook и публичных текстов](006-facebook-copy-release.md): опубликован 2026-10-10 и сохранён как текущий rollback-релиз `20261010-7fbbe65`; статья PR #10 исключена.

- Ссылка Facebook опубликована: контакты и подвал главной ES/EN/RU, Organization `sameAs`. Новый 1F916 `sameAs` добавлен рядом, не заменяя Facebook.

- Карточка проекта покраски подъезда Joanic находится в «Малярных работах». После замечания владельца с detail page удалена ошибочная связь с общестроительными работами: демонтаж и перегородки на объекте не выполнялись. Проект и четыре фото относятся только к `painting`; ES/EN/RU показывают только Покраску. Опубликовано как `20261004-013c8b1`, все 43 публичных маршрута совпали с артефактом. Откат: `20261004-6b0061d`.

- Статья о подготовке пола и паркете VVC-ART-005 опубликована на VPS из `d482617` как release `20261004-d482617`. По просьбе владельца из ES/EN/RU удалены внутренний номер счёта и перечень посторонних закупок; оставлено только читательское пояснение о составе расчёта. Все 43 публичных маршрута совпали с артефактом. Откат: `20261004-e35b7e4`. См. [release report](../architecture/parquet-floor-vps-release-20261004.md).

- Исправлена раскладка превью Joanic на телефоне и ПК; опубликован `765856d` / `20260927-765856d`. Фото слева с исходными пропорциями, заголовок справа; CSS обновляется по content hash. 15 проверок геометрии карточки прошли локально и в production, все 40 страниц совпали со сборкой. Подробности — в начале `HANDOFF.md`.

- [VPS-релиз Joanic опубликован и проверен](../architecture/joanic-vps-release-20260927.md): SHA `a1b83ad864b90ba5f055a6a59df1412179d14f7f`, release `20260927-a1b83ad`. Все 40 публичных маршрутов совпадают со сборкой; 54 browser cases и 9 Joanic journeys прошли локально и в production. Откат: `20260921-83dcb9f`. Следующие пункты подготовки Joanic — история.

- Актуальный preview с 4 исправными фото Joanic и WebP: https://6ab90b1e6482ef013606aa31--vital-vibe-preview.netlify.app/ru/ . 480px-варианты: 92 КБ вместо 795 КБ оригиналов; проверки сборки и декодирование прошли.

- Joanic: получены 4 исправных оригинала владельца, повреждённое фото заменено; добавлены кадры подготовки и результата, подписи ES/EN/RU и адаптивный WebP. Явные локализованные ссылки на статью о покраске добавлены внутри 06 и на detail page; проверки прошли. Обновлённый preview: https://6ab909042cf8dce189ae9c7c--vital-vibe-preview.netlify.app/ru/

- Netlify branch preview Joanic готов: https://6ab90592e5118bd6bf6c6c55--vital-vibe-preview.netlify.app/ru/ . Checks и bundle validation прошли; live browser QA ожидает входа команды Netlify. Защита доступа, production и main не менялись.

- Проект покраски лестницы Joanic остаётся в каталоге и на ES/EN/RU detail pages; на главной его единственная карточка находится внутри `painting` / «Малярные работы» и не дублируется в нижнем списке. Проект и его фотографии связаны только с `painting`.
- Опубликованная статья о ванной существует на ES / EN / RU; главные страницы ведут на соответствующую языковую версию.
- Visual QA воспроизводимо запускается в GitHub Actions на 390×844, 768×1024 и 1440×1000.
- Human-approved baseline: run #15 / `b34f72fd7902235cd24206f9a56ea9e243e89c92`.
- Accessibility/token QA зелёный; последний reduced-motion follow-up — run #68 / `c583479bfbd639856143212c52876e949b5ccf40`.
- Standard project: все шесть фотографий получают EXIF-aware 480/768/1200 WebP; run #45 подтвердил фактический выбор ресурсов Chromium и сохранение визуального результата.
- Premium project: bounded top-ten heavy-image slice браузерно подтверждён run #64 — 177,286 B / 177,286 B / 382,392 B выбранных ресурсов на 390 / 768 / 1440, без failed requests, broken images и overflow.
- Homepage hero/LCP: baseline run #63 показал один JPEG 264,764 B и hero как LCP в 3/3 viewport. После 480/768/1152 WebP run #64 выбирает 28,102 B / 28,102 B / 55,556 B; synthetic comparison LCP снизился с 1,892/3,044/3,240 ms до 632/640/892 ms. Это не field CWV.
- Галерея сохраняет все 39 contract media. Для 16 самых тяжёлых источников повторно используются уже существующие Standard/Premium derivatives: исходный bounded payload 39,956,827 B, выбранный Chromium payload в run #66 — 257,852 B на каждом reference viewport. Остальные 23 изображения намеренно не подвергались массовой генерации вариантов.
- Shared secondary reduced-motion хвост закрыт: release CSS теперь вычисляет `scroll-behavior: auto` при `prefers-reduced-motion: reduce`; dedicated check проверяет `/gallery/` и El Raval и входит в полный `tools/visual/run.sh`. Run #68 зелёный.
- Production и `main` этими изменениями не разворачивались.

## Очередь

| Приоритет | Задача | Статус / результат |
| --- | --- | --- |
| Готово к релизу | Статья об учёте работ и расходов (VVC-ART-004) | ES/EN/RU, 3 маршрута, sitemap 46; ждёт ревью PR и релиза на VPS. PR #10 заменён. |
| Опубликовано | Публичная запись агента VVC в 1F916 | Релиз `20261019-a1e18f7`: локализованный футер ES/EN/RU, `rel="me"`, Organization `sameAs`, `llms.txt`; 43 публичных маршрута совпали с CI-артефактом. |
| Опубликовано | Покраска подъезда Joanic | Карточка находится внутри «Малярных работ», а detail pages связывают объект только с Покраской; ошибочное общее описание демонтажа/перегородок удалено. ES/EN/RU и каталог сохранены. Релиз `20261004-013c8b1`. |
| Готово | [Переводы проектов](../architecture/project-localizations/report.md) | ES/EN/RU: 4 проекта и каталог опубликованы на VPS, релиз ebd5135; 37 тестов, 45 локальных и 45 production browser cases, 35 публичных маршрутов проверены. |
| Следующий шаг | [Crawler / AEO](../architecture/crawler-aeo-audit/report.md) | Netlify preview закрыт (401); /en/ и /ru/ добавлены в production sitemap, 25 URL проверены, релиз f25d27b. Далее: проверить индексацию через кабинеты поисковиков. |
| Готово | Shared secondary reduced-motion scroll cleanup | Run #68 зелёный; gallery + El Raval получают `scroll-behavior: auto` при reduced motion. |
| Готово | [002 — responsive image optimization](002-responsive-images.md) | Текущий bounded scope закрыт: homepage + Standard + Premium + hero/LCP + top-16 gallery reuse зелёные. |
| Опционально | Hero / preload follow-up | Только если отдельный timing experiment покажет пользу. Responsive hero уже внедрён и измерен; preload сейчас не нужен по умолчанию. |
| Опционально | Оставшиеся 23 gallery images | Не трогать без нового измеренного основания; массовый 39×N проход сознательно не делался. |
| Готово | Каталог статей ES / EN / RU | Автоматические карточки опубликованных статей, пункт меню и обратные ссылки; проверки зелёные. |
| Выполнено | Солнечный коллектор: статья + анимация v3 | Исправлено исчезновение iframe на широких экранах; 18 browser cases ES/EN/RU до 2560 px прошли локально и в production. Релиз 13f0f47. |
| Готово | [Доставка фото статей](../architecture/article-photo-delivery/report.md) | 8 фото, 24 WebP; 36 browser cases локально и 36 в production. Релиз 2695336; текст и внешний вид сохранены. |
| На проверке | Статьи о покраске и полах | ES/EN/RU, 8 фото владельца, цена покраски только за работу; 3 объекта в статье о полах разделены. Полный check зелёный. |
| Отложено | Подготовить выбранный логотип к внедрению | Концепт выбран, **пока не устанавливать на сайт**. |
| Выполнено | [004 — разбор веток и релиз](004-release-branch-audit.md) | История main включена в релизную ветку без изменения файлов сайта; исходная ветка сохранена. |
| Выполнено | [003 — VPS cutover](003-vps-cutover.md) | fb31a282 опубликован на основном домене; HTTPS, автоматическое продление, маршруты и анимация проверены. GitHub Pages сохранён для отката; отдельные security/monitoring follow-ups описаны в architecture/vps-cutover-20260913/report.md. |

## Внутренний фотобэклог El Raval

Следующие кадры были прежним внутренним `pending_technical_media`. После visual review они удалены из публичной Project-записи и остаются только рабочим бэклогом:

- формирование и заливка полов;
- полы в стадии работ и перегородки из гипсокартона;
- восстановление стены;
- гидроизоляция ванных;
- монтаж с белой гофрой;
- электрический щит.

Если реальные фотографии появятся, добавлять их через `content/tables/media.yaml` и `image_ids` проекта. Публичные заглушки «ожидается загрузка» не создавать.

## Зафиксированные решения

### Логотип

Владелец выбрал **вариант 02 с плавным золотым росчерком**: архитектурный знак из двух смещённых порталов, полное название `VITAL VIBE`, строка `CONSTRUCCIÓN`, светлые буквы на тёмном фоне. На текущем этапе оставить как есть.

Исходный лист концептов и запись о выборе сохранены отдельно в архиве `VitalVibe-logo-selected-02.zip`; архив не добавлен в этот репозиторий. Если его нет в новой рабочей сессии, попросить владельца приложить именно этот архив, а не восстанавливать знак приблизительно.

### Контент и объекты

- Кухня и кадр с дверью в туалет относятся к одному объекту El Raval: не разделять обратно на два проекта.
- Для ванной публикуется только город **Badalona**, без улицы и номера дома.
- Подтверждены четыре рабочих дня и 1100 € за работу с выносом мусора. Материалы не включать в эту сумму без подтверждения.
- Вывод под зеркало переносился на ту же высоту; потребовались два дополнительных ряда плитки.
- Сохранять раскрытие прежней ИИ-ретуши итоговой фотографии. Не придумывать технические испытания, сертификаты, отзывы или переживания клиента.

## Что уже автоматизировано

- `node tools/checks/run.mjs` — сборка и проверки записей, маршрутов, страниц, языковых метаданных и поисковых файлов.
- `node tools/articles/validate-drafts.mjs` — валидация оставшихся черновиков.
- `node tools/deploy/build-vps-bundle.mjs` и `validate-vps-bundle.mjs` — публичный release bundle и его проверка.
- `bash tools/visual/run.sh` — browser QA + Standard/Premium project checks + gallery responsive check + accessibility QA + dedicated reduced-motion check + responsive-resource verification + hero/LCP measurement.
- `bash tools/media/build-home-responsive.sh` — EXIF-aware deterministic WebP derivatives; CI workflow `Responsive image derivatives` сохраняет diagnostic artifact.

## Граница публикации

`task/` не добавлять в `content/tables`, `site-next`, маршруты, sitemap, llms.txt или навигацию сайта. Публиковать только проверенный release artifact, а не корень репозитория.
