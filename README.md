# content_maker
Делаем контент

Короткий сериал для Instagram Reels о том, как художница пишет небольшие картины маслом. Производство выпусков планируем вести в Codex на iMac.

**Начните с [текущего статуса сериала](STATUS.md)**, чтобы продолжить с последнего выполненного шага.

- [Текущий этап, решения и журнал работы](STATUS.md)
- [Карта этапов от идеи до Reels](docs/roadmap.md)
- [Концепция сериала и пилотный выпуск](docs/series.md)
- [Инструменты и процесс выпуска](docs/workflow.md)
- [Обзор фабрик контента для Instagram на GitHub](docs/github-research.md)
- [Как собирать сводки трендов для Reels](docs/trend-research.md)
- [Источники детской ностальгии для Reels](docs/nostalgic-reels-sources.md)
- [Библиотека ностальгических сюжетов канала](docs/nostalgic-story-library.md) — для отдельных видео в Higgsfield и рисованных сцен
- [Голос рассказчика и пробная озвучка](docs/voiceover.md)
- [Звуковой фон и эффекты в Remotion](docs/sound-design.md)
- [Как создать отдельный Instagram для сериала](docs/instagram-account.md)

## Скиллы анимации в Codex

[remotion-reels-workflow](.agents/skills/remotion-reels-workflow/SKILL.md) помогает собрать рисованную сцену в Remotion по приёмам классической анимации. Сначала проверяем действие в аниматике, затем закрепляем вид героя, задаём ключевые позы, тайминг и промежуточные фазы. Движение проверяем покадрово в одной композиции с двумя режимами предпросмотра, «с фоном» и «без фона». [Приёмы рисованной анимации](.agents/skills/remotion-reels-workflow/references/classical-animation.md)

[soyuzmultfilm-palette](.agents/skills/soyuzmultfilm-palette/SKILL.md) задаёт визуальный стиль серии: палитры героя и фона, подсказки для промптов, цветокоррекцию и титры в Remotion.

[reverse-perspective-animation](.agents/skills/reverse-perspective-animation/SKILL.md) описывает, как раскрывать пространство рисованного фона и проверять, что герой естественно взаимодействует с ним.

[higgsfield-reels-orchestrator](.agents/skills/higgsfield-reels-orchestrator/SKILL.md) описывает раскадровку, подготовку опорных кадров и передачу проверенных клипов в Remotion. Используем его для редких согласованных облачных планов. Команды **«сделай видео через магию»** и **«сделай по волшебству»** означают запрос на видео через Higgsfield. Перед запуском Codex всегда напоминает о расходе кредитов сервиса и ждёт вашего подтверждения.

На iMac подтяните `main`, откройте локальный проект в Codex и попросите: «Используй `$remotion-reels-workflow` и `$soyuzmultfilm-palette`. Возьми один план из раскадровки и собери пятисекундную пробу, где герой совершает видимое действие».

Документацию и карточки выпусков ведём в Markdown в этом репозитории. Исходные видео и экспорты храним отдельно на iMac.
