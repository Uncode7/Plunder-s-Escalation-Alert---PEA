from __future__ import annotations

# PEARL 1.0.3 — truthful Industrial Works stock display and ESI cache notice.
OVERRIDES: dict[str, dict[str, str]] = {
    "en": {
        "industrial_inventory_loaded_cache_notice": "Inventory loaded · {locations} location(s). ESI character assets may be cached by CCP for up to 1 hour.",
        "industrial_refresh_assets_cache_tooltip": "Loads the newest asset snapshot currently available from ESI. CCP may cache character assets for up to 1 hour, so docking/undocking or pressing refresh repeatedly cannot force an earlier update.",
    },
    "pt-BR": {
        "industrial_inventory_loaded_cache_notice": "Estoque carregado · {locations} local(is). Os assets do personagem podem ficar em cache no ESI da CCP por até 1 hora.",
        "industrial_refresh_assets_cache_tooltip": "Carrega o snapshot de assets mais recente disponível no ESI. A CCP pode manter os assets do personagem em cache por até 1 hora; desdockar/dockar ou apertar atualizar repetidamente não força uma atualização antes disso.",
    },
    "es": {
        "industrial_inventory_loaded_cache_notice": "Inventario cargado · {locations} ubicación(es). ESI puede mantener los assets del personaje en caché hasta 1 hora.",
        "industrial_refresh_assets_cache_tooltip": "Carga el snapshot de assets más reciente disponible en ESI. CCP puede mantener los assets del personaje en caché hasta 1 hora; acoplar/desacoplar o pulsar actualizar repetidamente no fuerza una actualización anterior.",
    },
    "fr": {
        "industrial_inventory_loaded_cache_notice": "Inventaire chargé · {locations} emplacement(s). ESI peut mettre en cache les assets du personnage jusqu’à 1 heure.",
        "industrial_refresh_assets_cache_tooltip": "Charge le snapshot d’assets le plus récent disponible via ESI. CCP peut mettre les assets du personnage en cache jusqu’à 1 heure ; s’amarrer/se désamarrer ou actualiser plusieurs fois ne force pas une mise à jour plus tôt.",
    },
    "de": {
        "industrial_inventory_loaded_cache_notice": "Bestand geladen · {locations} Ort(e). Charakter-Assets können von CCP im ESI bis zu 1 Stunde zwischengespeichert werden.",
        "industrial_refresh_assets_cache_tooltip": "Lädt den neuesten derzeit über ESI verfügbaren Asset-Snapshot. CCP kann Charakter-Assets bis zu 1 Stunde zwischenspeichern; wiederholtes Aktualisieren oder Andocken/Abdocken erzwingt keine frühere Aktualisierung.",
    },
    "it": {
        "industrial_inventory_loaded_cache_notice": "Inventario caricato · {locations} posizione/i. ESI può mantenere gli asset del personaggio in cache fino a 1 ora.",
        "industrial_refresh_assets_cache_tooltip": "Carica lo snapshot degli asset più recente disponibile da ESI. CCP può mantenere gli asset del personaggio in cache fino a 1 ora; attraccare/sganciare o aggiornare ripetutamente non forza un aggiornamento anticipato.",
    },
    "ru": {
        "industrial_inventory_loaded_cache_notice": "Запасы загружены · мест: {locations}. ESI CCP может кэшировать активы персонажа до 1 часа.",
        "industrial_refresh_assets_cache_tooltip": "Загружает самый свежий снимок активов, доступный через ESI. CCP может кэшировать активы персонажа до 1 часа; повторное обновление или док/андок не заставит ESI обновиться раньше.",
    },
    "zh-CN": {
        "industrial_inventory_loaded_cache_notice": "库存已加载 · {locations} 个地点。CCP 的 ESI 可能会将角色资产缓存最多 1 小时。",
        "industrial_refresh_assets_cache_tooltip": "加载 ESI 当前可提供的最新资产快照。CCP 可能会将角色资产缓存最多 1 小时；反复进出站或点击刷新无法强制提前更新。",
    },
}
