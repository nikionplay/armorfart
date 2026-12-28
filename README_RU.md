# Fart Horror — Armor Expansion

Три хоррор-комплекта брони для **Minecraft 1.20.1**:

- Панцирь Ползуна
- Облачение Сталкера
- Ритуальные доспехи

## Требования

- Minecraft 1.20.1
- Minecraft Forge 47.4.0 или совместимый Forge 47.x
- GeckoLib 4.8.6

## Скачать JAR

Последняя успешная сборка: [GitHub Actions — Build Forge mod](https://github.com/nikionplay/armorfart/actions/runs/52319269647)

Открой run → **Artifacts** → `farthorror-armor-forge-1.20.1`. Внутри ZIP лежит `farthorror-armor-0.1.0.jar`.

## Установка

1. Установи Forge 1.20.1 и GeckoLib 4.8.6.
2. Скопируй `farthorror-armor-0.1.0.jar` в папку `.minecraft/mods`.
3. Запусти профиль Forge 1.20.1.

## Сборка из исходников

При push в `main` GitHub Actions автоматически распаковывает source bundle и выполняет `gradle clean build` на Java 17 и Gradle 8.8. Готовый JAR загружается как artifact с именем `farthorror-armor-forge-1.20.1`.

> Сборка компилируется успешно. Игровая проверка рендера и способностей в запущенном клиенте Minecraft ещё не проведена.
